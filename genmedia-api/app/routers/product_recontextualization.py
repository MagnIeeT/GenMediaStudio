from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field, model_validator
from typing import Optional, List
from ..image_generation import ImageResponse
from ..utils import VertexAIError
from .. import product_recontext_service as recontext_s
from ..gcs_utils import (
    generate_public_url,
    upload_base64_to_gcs,
    copy_gcs_object_and_get_new_uri,
    SignedUrlError,
)
from .. import db
from google.cloud import firestore
import os
import requests
import google.auth
import google.auth.transport.requests
import json

router = APIRouter()

PRODUCT_RECONTEXT_INPUT_FOLDER = "product-recontext-inputs"
PRODUCT_RECONTEXT_GENERATED_FOLDER = "product-recontext-generated"


class ProductImageInput(BaseModel):
    """Represents a product image input, either as a GCS URI or Base64."""

    gcs_uri: Optional[str] = Field(
        None, description="GCS URI of the product image (gs://...)"
    )
    base64: Optional[str] = Field(
        None, description="Base64 encoded string of the product image"
    )
    mime_type: str = Field(
        "image/png",
        description="MIME type of the image (e.g., image/png, image/jpeg, image/webp)",
    )

    @model_validator(mode="after")
    def check_either_gcs_uri_or_base64(self):
        if not self.gcs_uri and not self.base64:
            raise ValueError(
                "Either gcs_uri or base64 must be provided for product image input."
            )
        if self.gcs_uri and self.base64:
            raise ValueError(
                "Only one of gcs_uri or base64 should be provided for product image input."
            )
        return self


class ProductRecontextRequest(BaseModel):
    """Request model for Product Recontextualization."""

    prompt: str = Field(
        ..., description="Text description of the scene to generate with the product."
    )
    product_images: List[ProductImageInput] = Field(
        ...,
        min_length=1,
        max_length=3,
        description="One to three images of the product.",
    )
    product_description: Optional[str] = Field(
        None, description="Optional short text description of the product."
    )
    enhance_prompt: Optional[bool] = Field(
        True, description="Whether or not to enhance/rewrite the input prompt."
    )
    base_steps: Optional[int] = Field(
        32,
        description="Controls image generation steps. Higher steps trade off quality with latency.",
    )
    sample_count: Optional[int] = Field(
        1, ge=1, le=4, description="The number of images to generate (1-4)."
    )
    seed: Optional[int] = Field(
        None,
        description="Optional random seed for image generation (not available with watermark). ",
    )
    safety_setting: Optional[str] = Field(
        "block_medium_and_above",
        description="Safety filter level.",
        pattern="^(block_low_and_above|block_medium_and_above|block_only_high|block_none)$",
    )
    person_generation: Optional[str] = Field(
        "allow_adult",
        description="Whether to allow generation of people.",
        pattern="^(dont_allow|allow_adult|allow_all)$",
    )
    add_watermark: Optional[bool] = Field(
        False, description="Whether to add an invisible watermark."
    )
    gemini_model: str = Field(
        "gemini-2.0-flash-exp",
        description="Gemini model to use for prompt generation (if enhance_prompt is True).",
    )


class ProductRecontextResponse(BaseModel):
    """Response model for Product Recontextualization."""

    generated_images: List[ImageResponse] = Field(
        ..., description="List of generated images with GCS URI and signed URL."
    )
    input_images: List[ImageResponse] = Field(
        ...,
        description="List of input images with GCS URI and signed URL (if uploaded).",
    )


@router.post(
    "/product-recontext/save/team/{team_id}",
    response_model=recontext_s.RecontextSaveSuccessResponse,
)
def save_product_recontext_route(
    team_id: str,
    request: recontext_s.RecontextSaveRequest,
    db_client: firestore.Client = Depends(db.get_db),
):
    """
    Saves a product recontextualization result to Firestore for a specific team.
    """
    try:
        saved_job = recontext_s.save_recontext_result(team_id, request, db_client)
        return recontext_s.RecontextSaveSuccessResponse(
            success=True,
            payload=recontext_s.RecontextSaveSuccessPayload(id=saved_job.id),
        )
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save product recontextualization result: {str(e)}",
        )


@router.get(
    "/product-recontext/team/{team_id}",
    response_model=recontext_s.AllRecontextResponse,
)
def get_all_saved_recontext_results_route(
    team_id: str, db_client: firestore.Client = Depends(db.get_db)
):
    """
    Retrieves all saved product recontextualization results for a specific team.
    """
    try:
        return recontext_s.get_all_saved_recontext_results(team_id, db_client)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve product recontextualization results: {str(e)}",
        )


@router.post("/product-recontext", response_model=ProductRecontextResponse)
async def product_recontext_route(request: ProductRecontextRequest):
    """
    Generate images of a product in a new scene using Product Recontextualization.
    """
    gcp_project_id = os.environ.get("GCP_PROJECT_ID")
    gcp_location = os.environ.get("GCP_LOCATION")
    if not gcp_project_id or not gcp_location:
        raise HTTPException(
            status_code=500,
            detail="GCP_PROJECT_ID or GCP_LOCATION not configured for Vertex AI.",
        )

    # Determine the output bucket and folder
    output_bucket_name = os.environ.get("GCS_BUCKET_NAME")

    input_images_response: List[ImageResponse] = []
    product_image_details: List[dict] = []

    try:
        # Process input product images
        for i, product_image_input in enumerate(request.product_images):
            gcs_uri = product_image_input.gcs_uri
            mime_type = product_image_input.mime_type

            if product_image_input.base64:
                uploaded_filename, uploaded_gcs_uri = upload_base64_to_gcs(
                    bucket_name=output_bucket_name,
                    base64_string=product_image_input.base64,
                    mime_type=mime_type,
                    default_folder=PRODUCT_RECONTEXT_INPUT_FOLDER,
                )
                gcs_uri = uploaded_gcs_uri
                input_blob_name = gcs_uri.replace(f"gs://{output_bucket_name}/", "")
                input_signed_url = generate_public_url(
                    output_bucket_name, input_blob_name
                )
                input_images_response.append(
                    ImageResponse(gcs_uri=gcs_uri, signed_url=input_signed_url)
                )

            elif product_image_input.gcs_uri:
                source_bucket = gcs_uri.split("/")[2]
                source_blob = "/".join(gcs_uri.split("/")[3:])

                # Copy the user-provided GCS image to our own bucket to ensure access
                new_gcs_uri, _ = copy_gcs_object_and_get_new_uri(
                    source_bucket_name=source_bucket,
                    source_blob_name=source_blob,
                    dest_bucket_name=output_bucket_name,
                    dest_folder=PRODUCT_RECONTEXT_INPUT_FOLDER,
                    new_filename_stem=f"recontext_input_{i}",
                )
                # Update gcs_uri to the new path for the rest of the process
                gcs_uri = new_gcs_uri
                input_blob_name = gcs_uri.replace(f"gs://{output_bucket_name}/", "")
                input_signed_url = generate_public_url(
                    output_bucket_name, input_blob_name
                )
                input_images_response.append(
                    ImageResponse(gcs_uri=gcs_uri, signed_url=input_signed_url)
                )

            if gcs_uri:
                product_image_details.append({"uri": gcs_uri, "mime_type": mime_type})
            else:
                raise ValueError(f"Could not obtain GCS URI for product image {i}")

        if not product_image_details:
            raise HTTPException(
                status_code=400, detail="No valid product images provided."
            )

        endpoint_path = f"projects/{gcp_project_id}/locations/{gcp_location}/publishers/google/models/imagen-product-recontext-preview-06-30"

        product_images_payload = []
        for image_detail in product_image_details:
            image_item = {
                "image": {"gcsUri": image_detail["uri"]},
                "mimeType": image_detail["mime_type"],
            }
            if request.product_description:
                image_item["productConfig"] = {
                    "productDescription": request.product_description
                }
            product_images_payload.append(image_item)

        instances_payload = [
            {
                "prompt": request.prompt,
                "productImages": product_images_payload,
            }
        ]

        parameters = {
            "sampleCount": request.sample_count,
            "baseSteps": request.base_steps,
            "enhancePrompt": request.enhance_prompt,
            "safetySetting": request.safety_setting,
            "personGeneration": request.person_generation,
            "addWatermark": request.add_watermark,
        }
        if request.seed is not None:
            parameters["seed"] = request.seed

        # Call the Vertex AI model using the REST API for better control and error handling
        try:
            creds, _ = google.auth.default(
                scopes=["https://www.googleapis.com/auth/cloud-platform"]
            )
            auth_req = google.auth.transport.requests.Request()
            creds.refresh(auth_req)
            access_token = creds.token
        except Exception as e:
            raise VertexAIError(
                "Failed to get application default credentials for Vertex AI.",
                details=str(e),
            )

        api_url = f"https://{gcp_location}-aiplatform.googleapis.com/v1/{endpoint_path}:predict"

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }

        payload = {"instances": instances_payload, "parameters": parameters}

        print(f"Calling Vertex AI Product Recontext model: {api_url}")
        print(f"Payload: {json.dumps(payload, indent=2)}")

        api_response = requests.post(
            api_url, headers=headers, json=payload, timeout=300
        )
        api_response.raise_for_status()
        prediction_response_json = api_response.json()

        print(f"Prediction Response: {prediction_response_json}")

        generated_images_response: List[ImageResponse] = []
        predictions = prediction_response_json.get("predictions", [])
        if predictions:
            for i, prediction in enumerate(predictions):
                generated_gcs_uri = None
                if "bytesBase64Encoded" in prediction and "mimeType" in prediction:
                    generated_base64 = prediction["bytesBase64Encoded"]
                    generated_mime_type = prediction["mimeType"]

                    _, generated_gcs_uri = upload_base64_to_gcs(
                        bucket_name=output_bucket_name,
                        base64_string=generated_base64,
                        mime_type=generated_mime_type,
                        default_folder=PRODUCT_RECONTEXT_GENERATED_FOLDER,
                    )
                elif "storageUri" in prediction:
                    generated_gcs_uri = prediction["storageUri"]

                if generated_gcs_uri:
                    # The GCS URI is complete, e.g., "gs://bucket/path/image.png"
                    # For generate_signed_url, we need the bucket and blob name separately.
                    uri_parts = generated_gcs_uri[len("gs://") :].split("/", 1)
                    if len(uri_parts) == 2:
                        gcs_bucket, gcs_blob = uri_parts
                    else:  # Should not happen with this model, but good to be safe
                        gcs_bucket = uri_parts[0]
                        gcs_blob = ""  # Root object

                    generated_signed_url = generate_public_url(gcs_bucket, gcs_blob)
                    generated_images_response.append(
                        ImageResponse(
                            gcs_uri=generated_gcs_uri, signed_url=generated_signed_url
                        )
                    )
                else:
                    print(
                        f"Warning: Prediction {i} in response did not contain expected fields for image data."
                    )

        if not generated_images_response:
            if "predictions" in prediction_response_json:
                raise ValueError(
                    "Vertex AI Product Recontext model returned no generated images."
                )
            else:
                raise ValueError(
                    f"Vertex AI Product Recontext model returned an unexpected response structure: {prediction_response_json}"
                )

        return ProductRecontextResponse(
            generated_images=generated_images_response,
            input_images=input_images_response,
        )

    except requests.exceptions.HTTPError as http_err:
        error_details = ""
        try:
            error_content = http_err.response.json()
            error_details = error_content.get("error", {}).get("message", str(http_err))
        except json.JSONDecodeError:
            error_details = str(http_err.response.text)
        print(f"HTTP error occurred with Product Recontext API: {error_details}")
        raise HTTPException(
            status_code=http_err.response.status_code, detail=error_details
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"Unexpected error in /product-recontext: {type(e).__name__} - {str(e)}")
        error_detail = str(e)
        if hasattr(e, "response") and hasattr(e.response, "text"):
            error_detail = e.response.text
        elif hasattr(e, "details"):
            error_detail = e.details

        raise HTTPException(
            status_code=500,
            detail=f"An unexpected error occurred during Product Recontext: {error_detail}",
        )
