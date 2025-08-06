import mimetypes
import os
import logging
from google import genai
from PIL import Image
from io import BytesIO
import uuid
from google.api_core import exceptions
from .utils import VertexAIError
from .gcs_utils import upload_to_gcs, upload_base64_to_gcs
from pydantic import BaseModel, Field, HttpUrl, field_validator
from typing import Optional, List, Union
import requests
import google.auth
import google.auth.transport.requests


# --- Pydantic Models for Virtual Try-On (VTON) ---


class VtonImageGcsInput(BaseModel):
    gcsUri: str = Field(..., description="GCS URI of the image.")


class VtonImageBytesInput(BaseModel):
    bytesBase64Encoded: str = Field(..., description="Base64 encoded image bytes.")


class VtonImage(BaseModel):
    image: Union[VtonImageGcsInput, VtonImageBytesInput]
    mimeType: Optional[str] = Field(
        "image/png",
        description="MIME type of the input image. Defaults to image/png. Acceptable formats: PNG, WEBP, JPEG.",
    )

    @field_validator("mimeType")
    def validate_mime_type(cls, v):
        if v not in ["image/png", "image/jpeg", "image/webp"]:
            raise ValueError(
                "Invalid mimeType. Must be one of 'image/png', 'image/jpeg', 'image/webp'."
            )
        return v


class VtonInstance(BaseModel):
    personImage: VtonImage = Field(..., description="The image of the person.")
    productImages: List[VtonImage] = Field(
        ...,
        description="List of product images. Currently, only one product image is supported by the VTON API.",
    )


class VtonParameters(BaseModel):
    sampleCount: Optional[int] = Field(
        1, ge=1, le=4, description="Number of images to generate (1-4). Default is 1."
    )
    baseSteps: Optional[int] = Field(
        32,
        gt=0,
        description="Controls image generation. Higher steps trade off quality with latency. Default is 32.",
    )
    seed: Optional[int] = Field(
        None,
        description="Random seed for image generation. Not available when addWatermark is true.",
    )
    safetySetting: Optional[str] = Field(
        "block_medium_and_above", description="Safety filter level."
    )
    personGeneration: Optional[str] = Field(
        "allow_adult", description="Controls generation of people."
    )
    addWatermark: Optional[bool] = Field(
        True, description="Whether to add an invisible watermark. Default is true."
    )
    # storageUri: Optional[str] = Field(None, description="GCS URI to store the generated images. If not provided, images are returned as base64.")
    # outputOptionsMimeType: Optional[str] = Field("image/png", alias="outputOptions.mimeType", description="Output image format.")
    # outputOptionsCompressionQuality: Optional[int] = Field(None, alias="outputOptions.compressionQuality", ge=0, le=100, description="Compression quality for JPEG output.")

    @field_validator("safetySetting")
    def validate_safety_setting(cls, v):
        if (
            v not in SUPPORTED_SAFETY_FILTER_LEVELS
        ):  # Assuming VTON uses similar safety levels
            raise ValueError(
                f"Invalid safetySetting. Supported values are: {SUPPORTED_SAFETY_FILTER_LEVELS}"
            )
        return v

    @field_validator("personGeneration")
    def validate_person_generation(cls, v):
        if (
            v not in SUPPORTED_PERSON_GENERATION
        ):  # Assuming VTON uses similar person generation options
            raise ValueError(
                f"Invalid personGeneration. Supported values are: {SUPPORTED_PERSON_GENERATION}"
            )
        return v


class VtonApiRequest(BaseModel):
    instances: List[VtonInstance]
    parameters: VtonParameters


class VtonPrediction(BaseModel):
    mimeType: str = Field(..., description="MIME type of the generated image.")
    bytesBase64Encoded: str = Field(..., description="Base64 encoded generated image.")


class VtonApiResponse(BaseModel):
    predictions: List[VtonPrediction]
    deployedModelId: Optional[str] = None  # Vertex AI often includes this


# --- Pydantic Models for our new /virtual-try-on endpoint ---


class InputImage(BaseModel):
    base64: Optional[str] = Field(None, description="Base64 encoded image string.")
    gcs_uri: Optional[str] = Field(None, description="GCS URI for an existing image.")
    mime_type: Optional[str] = Field(
        None, description="MIME type of the input image if base64 is provided."
    )

    @field_validator("mime_type")
    def validate_mime_type(cls, v):
        if v and v not in ["image/png", "image/jpeg", "image/webp"]:
            raise ValueError(
                "Invalid mime_type. Must be one of 'image/png', 'image/jpeg', 'image/webp'."
            )
        return v

    @field_validator("gcs_uri")
    def validate_gcs_uri(cls, v):
        if v and not v.startswith("gs://"):
            raise ValueError("Invalid gcs_uri. Must start with 'gs://'.")
        return v


class VirtualTryOnRequest(BaseModel):
    person_image: InputImage = Field(..., description="Image of the person/model.")
    product_image: InputImage = Field(..., description="Image of the product.")
    sample_count: Optional[int] = Field(
        1, ge=1, le=4, description="Number of images to generate (1-4). Default is 1."
    )
    base_steps: Optional[int] = Field(
        32,
        gt=0,
        description="Controls image generation. Higher steps trade off quality with latency. Default is 32.",
    )
    seed: Optional[int] = Field(
        None,
        description="Random seed for image generation. Not available when add_watermark is true.",
    )
    safety_setting: Optional[str] = Field(
        "block_medium_and_above", description="Safety filter level."
    )
    person_generation: Optional[str] = Field(
        "allow_adult", description="Controls generation of people."
    )
    add_watermark: Optional[bool] = Field(
        False, description="Whether to add an invisible watermark. Default is true."
    )

    # Ensure at least one field is provided for each image
    @field_validator("person_image")
    def check_person_image_fields(cls, v):
        if v.base64 and not v.mime_type:
            raise ValueError(
                "'mime_type' is required when 'base64' is provided for person_image."
            )
        if not v.base64 and not v.gcs_uri:
            raise ValueError(
                "Either 'base64' or 'gcs_uri' must be provided for person_image."
            )
        if v.base64 and v.gcs_uri:
            raise ValueError(
                "Provide either 'base64' or 'gcs_uri' for person_image, not both."
            )
        return v

    @field_validator("product_image")
    def check_product_image_fields(cls, v):
        if v.base64 and not v.mime_type:
            raise ValueError(
                "'mime_type' is required when 'base64' is provided for product_image."
            )
        if not v.base64 and not v.gcs_uri:
            raise ValueError(
                "Either 'base64' or 'gcs_uri' must be provided for product_image."
            )
        if v.base64 and v.gcs_uri:
            raise ValueError(
                "Provide either 'base64' or 'gcs_uri' for product_image, not both."
            )
        return v

    @field_validator("safety_setting")
    def validate_safety_setting(cls, v):
        if v and v not in SUPPORTED_SAFETY_FILTER_LEVELS:
            raise ValueError(
                f"Invalid safety_setting. Supported values are: {SUPPORTED_SAFETY_FILTER_LEVELS}"
            )
        return v

    @field_validator("person_generation")
    def validate_person_generation(cls, v):
        if v and v not in SUPPORTED_PERSON_GENERATION:
            raise ValueError(
                f"Invalid person_generation. Supported values are: {SUPPORTED_PERSON_GENERATION}"
            )
        return v


class ImageResponse(BaseModel):
    gcs_uri: str
    signed_url: HttpUrl


class VirtualTryOnResponse(BaseModel):
    original_person_image: Optional[ImageResponse] = None
    original_product_image: Optional[ImageResponse] = None
    generated_images: List[ImageResponse]


def save_binary_file(file_name, data):
    """Saves binary data to a local file."""
    with open(file_name, "wb") as f:
        f.write(data)
    print(f"File saved to: {file_name}")


IMAGEN_MODELS = {
    "imagen4": "imagen-4.0-generate-preview-06-06",
    "imagen4-ultra": "imagen-4.0-ultra-generate-preview-06-06",
    "imagen-fast": "imagen-4.0-fast-generate-preview-06-06",
}

SUPPORTED_ASPECT_RATIOS = ["1:1", "3:4", "4:3", "9:16", "16:9"]
MAX_PROMPT_TOKENS = 480
SUPPORTED_SAFETY_FILTER_LEVELS = [
    "block_low_and_above",
    "block_medium_and_above", 
    "block_only_high",
    "block_none",
    "block_few"
]
SUPPORTED_PERSON_GENERATION = ["dont_allow", "allow_adult", "allow_all"]
SUPPORTED_MIME_TYPES = ["image/png", "image/jpeg"]
MAX_IMAGES_PER_REQUEST = 4


def generate_image_imagen(
    prompt: str,
    bucket_name: str,
    model: str = "imagen4",
    number_of_images: int = 1,
    aspect_ratio: str = "1:1",
    negative_prompt: str = "",
    person_generation: str = "allow_all",
    safety_filter_level: str = "block_few",
    add_watermark: bool = True,
    output_mime_type: str = "image/png",
    seed: Optional[int] = None,
):
    """Generates an image using the imagen model and uploads to GCS."""
    if number_of_images > MAX_IMAGES_PER_REQUEST:
        raise ValueError(f"Number of images cannot exceed {MAX_IMAGES_PER_REQUEST}.")
    if seed is not None and add_watermark:
        raise ValueError(
            "The 'seed' parameter cannot be used when 'add_watermark' is set to true."
        )
    if aspect_ratio not in SUPPORTED_ASPECT_RATIOS:
        raise ValueError(
            f"Invalid aspect ratio: {aspect_ratio}. Supported ratios are: {SUPPORTED_ASPECT_RATIOS}"
        )
    if safety_filter_level not in SUPPORTED_SAFETY_FILTER_LEVELS:
        raise ValueError(
            f"Invalid safety_filter_level: {safety_filter_level}. Supported values are: {SUPPORTED_SAFETY_FILTER_LEVELS}"
        )
    if person_generation not in SUPPORTED_PERSON_GENERATION:
        raise ValueError(
            f"Invalid person_generation: {person_generation}. Supported values are: {SUPPORTED_PERSON_GENERATION}"
        )
    if output_mime_type not in SUPPORTED_MIME_TYPES:
        raise ValueError(
            f"Invalid output_mime_type: {output_mime_type}. Supported values are: {SUPPORTED_MIME_TYPES}"
        )

    project_id = os.environ.get("GCP_PROJECT_ID")
    location = os.environ.get("GCP_LOCATION")

    # Use a single regional client for all operations
    client = genai.Client(vertexai=True, project=project_id, location=location)

    try:
        # Use the specified flash model for token counting
        token_count_response = client.models.count_tokens(
            model="gemini-2.5-flash", contents=[prompt]
        )
        if (
            token_count_response.total_tokens is not None
            and token_count_response.total_tokens > MAX_PROMPT_TOKENS
        ):
            raise ValueError(
                f"Prompt is too long. Maximum token count is {MAX_PROMPT_TOKENS}, but got {token_count_response.total_tokens}."
            )
    except exceptions.GoogleAPICallError as e:
        raise VertexAIError("Vertex AI API Error during token counting", details=str(e))

    actual_model_name = IMAGEN_MODELS[model]

    try:
        result = client.models.generate_images(
            model=actual_model_name,
            prompt=prompt,
            config=dict(
                number_of_images=number_of_images,
                output_mime_type=output_mime_type,
                person_generation=person_generation,
                aspect_ratio=aspect_ratio,
                add_watermark=add_watermark,
                safety_filter_level=safety_filter_level,
                negative_prompt=negative_prompt,
                seed=seed,
            ),
        )
    except exceptions.GoogleAPICallError as e:
        raise VertexAIError(
            "Vertex AI API Error during image generation", details=str(e.message)
        )

    if result.generated_images:
        results = []
        for i, generated_image in enumerate(result.generated_images):
            if generated_image.image and generated_image.image.image_bytes:
                image = Image.open(BytesIO(generated_image.image.image_bytes))

                file_extension = mimetypes.guess_extension(output_mime_type) or ".png"
                # Use the /tmp directory for the local file
                local_file_name = f"/tmp/{uuid.uuid4()}{file_extension}"
                image.save(local_file_name)

                # Ensure the gcs_blob_name is correctly formatted
                base_filename = os.path.basename(local_file_name)
                gcs_blob_name = f"generated-images/{base_filename}"

                image_filename, gcs_uri = upload_to_gcs(
                    bucket_name, local_file_name, gcs_blob_name
                )

                os.remove(local_file_name)  # Clean up local file
                results.append((image_filename, gcs_uri))
            else:
                logging.warning(f"Generated image {i+1} has no image bytes - possibly filtered by safety/content policies")
        
        if not results:
            logging.warning("No valid images were generated - all may have been filtered by safety/content policies")
        return results
    else:
        logging.warning("No images were generated by the model - possibly due to content policy restrictions")
        return []


# Define the VTON model endpoint name (as per documentation)
# VTON_MODEL_ID = "virtual-try-on-exp-05-31"
VTON_MODEL_ID = "virtual-try-on-preview-08-04"
VTON_GENERATED_FOLDER = "vton-generated-images"


async def generate_virtual_try_on_image(
    person_image_gcs_uri: str,
    person_image_mime_type: str,
    product_image_gcs_uri: str,
    product_image_mime_type: str,
    params: VtonParameters,  # Use the Pydantic model for parameters
):
    """
    Calls the Vertex AI VTON model, uploads generated images to GCS, and returns their GCS URIs.
    """
    project_id = os.environ.get("GCP_PROJECT_ID")
    location = os.environ.get("GCP_LOCATION")  # Region for the API endpoint
    bucket_name = os.environ.get("GCS_BUCKET_NAME")

    if not all([project_id, location, bucket_name]):
        raise ValueError(
            "Missing required environment variables: GCP_PROJECT_ID, GCP_LOCATION, GCS_BUCKET_NAME"
        )

    # Get Application Default Credentials
    try:
        creds, _ = google.auth.default(
            scopes=["https://www.googleapis.com/auth/cloud-platform"]
        )
        auth_req = google.auth.transport.requests.Request()
        creds.refresh(auth_req)
        access_token = creds.token
    except Exception as e:
        raise VertexAIError(
            "Failed to get application default credentials for VTON.", details=str(e)
        )

    # Construct the VTON API request payload
    # The VTON API expects GCS URIs for the images in the 'image' field, not nested.
    vton_instance = VtonInstance(
        personImage=VtonImage(
            image=VtonImageGcsInput(gcsUri=person_image_gcs_uri),
            mimeType=person_image_mime_type,
        ),
        productImages=[
            VtonImage(
                image=VtonImageGcsInput(gcsUri=product_image_gcs_uri),
                mimeType=product_image_mime_type,
            )
        ],
    )

    vton_api_request_payload = VtonApiRequest(
        instances=[vton_instance], parameters=params
    ).model_dump_json(exclude_none=True)  # Use model_dump_json for Pydantic v2+

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    # The endpoint structure from the cURL example:
    # https://${REGION}-aiplatform.googleapis.com/v1/projects/${PROJECT}/locations/${REGION}/publishers/google/models/virtual-try-on-exp-05-31:predict
    vton_api_url = f"https://{location}-aiplatform.googleapis.com/v1/projects/{project_id}/locations/{location}/publishers/google/models/{VTON_MODEL_ID}:predict"

    print(f"Calling VTON API: {vton_api_url}")
    print(f"VTON API Payload: {vton_api_request_payload}")

    generated_image_gcs_uris = []

    try:
        response = requests.post(
            vton_api_url, headers=headers, data=vton_api_request_payload, timeout=300
        )  # Increased timeout for potentially long VTON process
        response.raise_for_status()  # Raises an HTTPError for bad responses (4XX or 5XX)

        vton_api_response = VtonApiResponse.model_validate_json(
            response.content
        )  # Use model_validate_json

        if vton_api_response.predictions:
            for i, prediction in enumerate(vton_api_response.predictions):
                generated_image_base64 = prediction.bytesBase64Encoded
                generated_image_mime_type = prediction.mimeType

                # Define a blob name for the generated image
                file_extension = (
                    mimetypes.guess_extension(generated_image_mime_type) or ".png"
                )
                generated_blob_name = f"{VTON_GENERATED_FOLDER}/{uuid.uuid4()}-prediction-{i}{file_extension}"

                # Upload the base64 generated image to GCS
                _, gcs_uri = upload_base64_to_gcs(
                    bucket_name=bucket_name,
                    base64_string=generated_image_base64,
                    desired_blob_name=generated_blob_name,
                    default_folder=VTON_GENERATED_FOLDER,
                    mime_type=generated_image_mime_type,
                )
                generated_image_gcs_uris.append(gcs_uri)
        else:
            print("VTON API returned no predictions.")
            # Potentially raise an error or return an empty list with a warning

    except requests.exceptions.HTTPError as http_err:
        # Attempt to parse error details from Vertex AI response
        error_details = ""
        try:
            error_content = http_err.response.json()
            error_details = error_content.get("error", {}).get("message", str(http_err))
        except ValueError:  # If response is not JSON
            error_details = str(http_err.response.text)
        print(f"HTTP error occurred with VTON API: {error_details}")
        raise VertexAIError(
            f"VTON API request failed with status {http_err.response.status_code}",
            details=error_details,
        )
    except requests.exceptions.RequestException as req_err:
        print(f"Request error occurred with VTON API: {req_err}")
        raise VertexAIError(
            "VTON API request failed due to a network issue or invalid request.",
            details=str(req_err),
        )
    except Exception as e:
        print(f"An unexpected error occurred during VTON processing: {e}")
        # Log the actual payload for debugging if it's not too large or sensitive
        # print(f"Failed payload: {vton_api_request_payload}")
        raise VertexAIError(
            "An unexpected error occurred while processing the VTON request.",
            details=str(e),
        )

    return generated_image_gcs_uris
