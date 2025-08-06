import os
import mimetypes
import uuid
from google import genai
from google.genai import types
from google.api_core import exceptions
from google.cloud import firestore, storage
from vertexai.vision_models import ImageGenerationModel, ImageGenerationResponse
from google.genai.types import (
    RawReferenceImage,
    MaskReferenceImage,
    MaskReferenceConfig,
    EditImageConfig,
    Image,
)
from .gcs_utils import (
    upload_base64_to_gcs,
    copy_gcs_object_and_get_new_uri,
    generate_public_url,
)
from .utils import VertexAIError, SignedUrlError
from .prompts import PRODUCT_PHOTOSHOOT_GEMINI_PROMPT
from . import db
from fastapi import Depends
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from datetime import datetime
from google.api_core.exceptions import Conflict


# --- Pydantic Models for Firestore Persistence ---


class PhotoshootSaveRequest(BaseModel):
    name: str
    generated_image_uri: str = Field(
        ..., description="GCS URI of the selected generated image."
    )
    input_product_image_uri: str = Field(
        ..., description="GCS URI of the original product image used."
    )
    prompt_used: str = Field(
        ..., description="The background prompt used for generation."
    )
    aspect_ratio: str
    output_mime_type: str


class PhotoshootJob(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    generated_image_uri: str
    input_product_image_uri: str
    prompt_used: str
    aspect_ratio: str
    output_mime_type: str
    created_at: Optional[datetime] = None


class PhotoshootSaveSuccessPayload(BaseModel):
    id: str


class PhotoshootSaveSuccessResponse(BaseModel):
    success: bool
    payload: PhotoshootSaveSuccessPayload


class ImageWithSignedUrl(BaseModel):
    gcs_uri: str
    signed_url: HttpUrl


class PhotoshootJobResponse(BaseModel):
    id: str
    name: str
    generated_image: ImageWithSignedUrl
    input_product_image: ImageWithSignedUrl
    prompt_used: str
    aspect_ratio: str
    output_mime_type: str
    created_at: datetime


class AllPhotoshootsResponse(BaseModel):
    product_photoshoots: List[PhotoshootJobResponse]


# --- Helper Functions ---


def _get_photoshoots_collection(team_id: str, db_client: firestore.Client):
    return (
        db_client.collection("teams")
        .document(team_id)
        .collection("product_photoshoots")
    )


def _get_public_url_for_uri(gcs_uri: str) -> Optional[HttpUrl]:
    """Helper to get a signed URL from a GCS URI."""
    if not gcs_uri:
        return None
    try:
        bucket_name, blob_name = gcs_uri.replace("gs://", "").split("/", 1)
        return generate_public_url(bucket_name, blob_name)
    except (ValueError, SignedUrlError) as e:
        print(f"Could not generate signed URL for {gcs_uri}: {e}")
        # Return a placeholder or None
        return HttpUrl("https://storage.googleapis.com/placeholder.png")


def _create_photoshoot_job_response(job_data: dict) -> PhotoshootJobResponse:
    """Creates a PhotoshootJobResponse from Firestore data."""
    return PhotoshootJobResponse(
        id=job_data["id"],
        name=job_data["name"],
        generated_image=ImageWithSignedUrl(
            gcs_uri=job_data["generated_image_uri"],
            signed_url=_get_public_url_for_uri(job_data["generated_image_uri"]),
        ),
        input_product_image=ImageWithSignedUrl(
            gcs_uri=job_data["input_product_image_uri"],
            signed_url=_get_public_url_for_uri(job_data["input_product_image_uri"]),
        ),
        prompt_used=job_data["prompt_used"],
        aspect_ratio=job_data["aspect_ratio"],
        output_mime_type=job_data["output_mime_type"],
        created_at=job_data["created_at"],
    )


# --- Service Functions ---


def save_photoshoot_result(
    team_id: str,
    save_request: PhotoshootSaveRequest,
    db_client: firestore.Client = Depends(db.get_db),
) -> PhotoshootJob:
    photoshoots_collection = _get_photoshoots_collection(team_id, db_client)
    job = PhotoshootJob(**save_request.model_dump())
    job_ref = photoshoots_collection.document(job.id)

    try:
        job_doc = job.model_dump()
        job_doc["created_at"] = firestore.SERVER_TIMESTAMP
        job_ref.create(job_doc)
    except Conflict:
        raise ValueError(f"Photoshoot result with id {job.id} already exists.")

    created_doc = job_ref.get()
    if not created_doc.exists:
        raise ValueError(
            f"Could not retrieve photoshoot result with id {job.id} after creation."
        )

    return PhotoshootJob(**created_doc.to_dict())


def get_all_saved_photoshoots(
    team_id: str, db_client: firestore.Client = Depends(db.get_db)
) -> AllPhotoshootsResponse:
    photoshoots_collection = _get_photoshoots_collection(team_id, db_client)
    photoshoot_jobs = []
    for doc in photoshoots_collection.order_by(
        "created_at", direction=firestore.Query.DESCENDING
    ).stream():
        photoshoot_jobs.append(_create_photoshoot_job_response(doc.to_dict()))
    return AllPhotoshootsResponse(product_photoshoots=photoshoot_jobs)


def generate_product_background_prompt(
    image_bytes: bytes,
    mime_type: str,
    gemini_model_name: str = "gemini-2.5-flash",
    gemini_prompt: str = PRODUCT_PHOTOSHOOT_GEMINI_PROMPT,
) -> str:
    """
    Generates a descriptive background prompt for a product image using Gemini.

    Args:
        image_bytes: The product image in bytes.
        mime_type: The MIME type of the image (e.g., "image/jpeg", "image/png").
        gemini_model_name: The name of the Gemini model to use.
        gemini_prompt: The instructional prompt to guide the Gemini model.

    Returns:
        A string containing the suggested background prompt.

    Raises:
        VertexAIError: If there's an issue with the Gemini API call.
        ValueError: If image_bytes is empty or mime_type is not provided.
    """
    if not image_bytes:
        raise ValueError("Image bytes cannot be empty.")
    if not mime_type:
        raise ValueError("MIME type must be provided for the image.")

    try:
        # Configure Gemini for Vertex AI using correct API
        project_id = os.environ.get("GCP_PROJECT_ID")
        location = os.environ.get("GCP_LOCATION", "global")
        if not project_id:
            raise VertexAIError(
                "GCP_PROJECT_ID must be set for Gemini.",
                details="Missing environment variables",
            )

        # Create client using the correct API structure
        client = genai.Client(
            vertexai=True,
            project=project_id,
            location=location,
        )

        # Meta-prompt to guide Gemini
        prompt_instructions = gemini_prompt

        # Create image part from bytes using the correct method
        image_part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)

        contents = [
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=prompt_instructions), image_part],
            )
        ]

        # Generate content configuration
        generate_content_config = types.GenerateContentConfig(
            temperature=0.7,  # Slightly creative but controlled
            top_p=0.9,
            max_output_tokens=4096,  # Increased to avoid MAX_TOKENS cutoff
            safety_settings=[
                types.SafetySetting(
                    category="HARM_CATEGORY_HATE_SPEECH",
                    threshold="BLOCK_MEDIUM_AND_ABOVE",
                ),
                types.SafetySetting(
                    category="HARM_CATEGORY_DANGEROUS_CONTENT",
                    threshold="BLOCK_MEDIUM_AND_ABOVE",
                ),
                types.SafetySetting(
                    category="HARM_CATEGORY_SEXUALLY_EXPLICIT",
                    threshold="BLOCK_MEDIUM_AND_ABOVE",
                ),
                types.SafetySetting(
                    category="HARM_CATEGORY_HARASSMENT",
                    threshold="BLOCK_MEDIUM_AND_ABOVE",
                ),
            ],
        )

        # Call the API using the correct method
        response = client.models.generate_content(
            model=gemini_model_name, contents=contents, config=generate_content_config
        )

        # Extract the response text directly
        if response and hasattr(response, "candidates") and response.candidates:
            candidate = response.candidates[0]
            if (
                hasattr(candidate, "content")
                and candidate.content
                and hasattr(candidate.content, "parts")
            ):
                full_text = "".join(
                    part.text
                    for part in candidate.content.parts
                    if hasattr(part, "text") and part.text
                )
                return full_text.strip()

        # If no content found
        raise VertexAIError(
            "Gemini returned no valid content for the prompt.", details=str(response)
        )

    except exceptions.GoogleAPICallError as e:
        # Catch specific Google API errors
        raise VertexAIError(f"Gemini API call failed: {e.message}", details=str(e))
    except TypeError as e:
        # Handle type errors which often indicate wrong parameter formats
        import traceback

        error_details = {
            "error_message": str(e),
            "traceback": traceback.format_exc(),
            "function": "generate_product_background_prompt",
        }
        print(f"TypeError in generate_product_background_prompt: {str(e)}")
        print(f"Full traceback: {traceback.format_exc()}")
        raise VertexAIError(
            f"Parameter type error - likely incorrect API usage: {str(e)}",
            details=error_details,
        )
    except AttributeError as e:
        # Handle SDK compatibility issues with detailed error info
        import traceback

        error_details = {
            "error_message": str(e),
            "traceback": traceback.format_exc(),
            "function": "generate_product_background_prompt",
        }
        print(f"AttributeError in generate_product_background_prompt: {str(e)}")
        print(f"Full traceback: {traceback.format_exc()}")
        raise VertexAIError(
            f"SDK compatibility error - this might be due to incorrect API usage: {str(e)}",
            details=error_details,
        )
    except Exception as e:
        # Catch any other unexpected errors
        # Log the error for debugging: print(f"Unexpected error in generate_product_background_prompt: {e}")
        raise VertexAIError(
            f"An unexpected error occurred while generating the product background prompt: {str(e)}",
            details=type(e).__name__,
        )


# Assuming gcs_utils.py will have a generic upload_bytes_to_gcs or similar
# For now, let's assume direct usage of storage client for this service, or refine later.


EDIT_MODEL_NAME = "imagen-3.0-capability-001"


def generate_photoshoot_image_imagen3(
    input_image_gcs_uri: str,
    prompt: str,
    num_images: int,
    aspect_ratio: str,
    operation_mode: str,  # "background_swap" or "outpaint"
    output_mime_type: str,  # For saving the output
    output_bucket_name: str,
    output_folder: str,
    project_id: str,
    location: str,
) -> list[tuple[str, str]]:
    """
    Generates a new image by editing the background of an input product image using Imagen3.
    Supports both background swap and outpainting operations.

    Args:
        input_image_gcs_uri: GCS URI of the product image.
        prompt: The new background prompt (likely from Gemini).
        num_images: Number of images to generate.
        aspect_ratio: Desired aspect ratio (may be constrained by edit mode).
        operation_mode: Either "background_swap" or "outpaint".
        output_mime_type: MIME type for the output image (e.g., "image/png").
        output_bucket_name: GCS bucket to save generated images.
        output_folder: GCS folder within the bucket to save images.
        project_id: GCP Project ID.
        location: GCP Location/Region.

    Returns:
        A list of tuples, each (gcs_uri, filename) for generated images.
    """

    client = genai.Client(vertexai=True, project=project_id, location=location)

    # Download the image from GCS to pass as bytes
    storage_client = storage.Client()
    gcs_path = input_image_gcs_uri.replace("gs://", "")
    bucket_name, blob_name = gcs_path.split("/", 1)
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(blob_name)
    image_bytes = blob.download_as_bytes()

    # Create the image reference using the exact pattern from Google documentation
    reference_image = Image(image_bytes=image_bytes)
    raw_ref = RawReferenceImage(reference_image=reference_image, reference_id=0)

    # Configure mask and edit mode based on operation_mode
    if operation_mode == "background_swap":
        # For background swap: use automatic background detection
        mask_ref = MaskReferenceImage(
            reference_id=1,
            reference_image=None,
            config=MaskReferenceConfig(
                mask_mode="MASK_MODE_BACKGROUND",
            ),
        )
        edit_mode = "EDIT_MODE_BGSWAP"
    elif operation_mode == "outpaint":
        # For outpainting: use foreground detection (preserves the main subject)
        mask_ref = MaskReferenceImage(
            reference_id=1,
            reference_image=None,
            config=MaskReferenceConfig(
                mask_mode="MASK_MODE_FOREGROUND",
            ),
        )
        edit_mode = "EDIT_MODE_OUTPAINT"
    else:
        raise ValueError(
            f"Invalid operation_mode: {operation_mode}. Must be 'background_swap' or 'outpaint'."
        )

    # Use EditImageConfig with the determined edit mode
    config = EditImageConfig(
        edit_mode=edit_mode,
        number_of_images=num_images,
        aspect_ratio=aspect_ratio,
    )

    print(f"Calling edit_image API with model: {EDIT_MODEL_NAME}")
    image = client.models.edit_image(
        model=EDIT_MODEL_NAME,
        prompt=prompt,
        reference_images=[raw_ref, mask_ref],
        config=config,
    )

    print(f"Successfully generated {len(image.generated_images)} images")
    results = []
    upload_client = storage.Client()
    upload_bucket = upload_client.bucket(output_bucket_name)

    for i, generated_image in enumerate(image.generated_images):
        # Extract image bytes following documentation pattern
        generated_bytes = generated_image.image.image_bytes
        print(f"Generated image {i} using {len(generated_bytes)} bytes")

        file_extension = (
            mimetypes.guess_extension(output_mime_type)
            or f".{output_mime_type.split('/')[-1]}"
        )
        img_filename = f"photoshoot_edited_{uuid.uuid4()}_{i}{file_extension}"
        blob_name = f"{output_folder.strip('/')}/{img_filename}"

        blob = upload_bucket.blob(blob_name)
        blob.upload_from_string(generated_bytes, content_type=output_mime_type)

        gcs_uri = f"gs://{output_bucket_name}/{blob_name}"
        results.append((gcs_uri, img_filename))
        print(f"Uploaded edited image to {gcs_uri}")

    return results
