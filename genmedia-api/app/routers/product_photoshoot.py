from fastapi import APIRouter, HTTPException, Depends
from ..photoshoot_models import (
    ProductPhotoshootPromptRequest,
    ProductPhotoshootPromptResponse,
    ProductPhotoshootGenerateRequest,
    ProductPhotoshootGenerateResponse,
    GeneratedImageDetail,
)
from .. import photoshoot_service
from ..gcs_utils import (
    generate_signed_url,
    upload_base64_to_gcs,
    copy_gcs_object_and_get_new_uri,
    SignedUrlError,
)
from ..utils import VertexAIError
from .. import db
from google.cloud import firestore, storage
import os

router = APIRouter()

PHOTOSHOOT_INPUT_FOLDER = "photoshoot-inputs"
PHOTOSHOOT_GENERATED_FOLDER = "photoshoot-generated"


@router.post(
    "/product-photoshoot/save/team/{team_id}",
    response_model=photoshoot_service.PhotoshootSaveSuccessResponse,
)
def save_product_photoshoot_route(
    team_id: str,
    request: photoshoot_service.PhotoshootSaveRequest,
    db_client: firestore.Client = Depends(db.get_db),
):
    """
    Saves a product photoshoot result to Firestore for a specific team.
    """
    try:
        saved_job = photoshoot_service.save_photoshoot_result(
            team_id, request, db_client
        )
        return photoshoot_service.PhotoshootSaveSuccessResponse(
            success=True,
            payload=photoshoot_service.PhotoshootSaveSuccessPayload(id=saved_job.id),
        )
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to save photoshoot result: {str(e)}"
        )


@router.get(
    "/product-photoshoot/team/{team_id}",
    response_model=photoshoot_service.AllPhotoshootsResponse,
)
def get_all_saved_photoshoots_route(
    team_id: str, db_client: firestore.Client = Depends(db.get_db)
):
    """
    Retrieves all saved product photoshoot results for a specific team.
    """
    try:
        return photoshoot_service.get_all_saved_photoshoots(team_id, db_client)
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to retrieve photoshoot results: {str(e)}"
        )


@router.post(
    "/product-photoshoot/suggest-prompt", response_model=ProductPhotoshootPromptResponse
)
async def suggest_product_photoshoot_prompt(request: ProductPhotoshootPromptRequest):
    gcp_project_id = os.environ.get("GCP_PROJECT_ID")
    gcp_location = os.environ.get("GCP_LOCATION")  # Required for Gemini client
    if not gcp_project_id or not gcp_location:
        raise HTTPException(
            status_code=500,
            detail="GCP_PROJECT_ID or GCP_LOCATION not configured for Gemini.",
        )

    bucket_name = os.environ.get("GCS_BUCKET_NAME")
    input_image_gcs_uri = None
    processed_image_blob_name = None  # To store the path within the bucket

    try:
        if request.image_base64:
            _, input_image_gcs_uri = upload_base64_to_gcs(
                bucket_name=bucket_name,
                base64_string=request.image_base64,
                default_folder=PHOTOSHOOT_INPUT_FOLDER,
                mime_type=request.mime_type.value,  # Get value from Enum
            )

        elif request.image_gcs_uri:
            source_bucket = request.image_gcs_uri.split("/")[2]
            source_blob = "/".join(request.image_gcs_uri.split("/")[3:])

            input_image_gcs_uri, new_filename = copy_gcs_object_and_get_new_uri(
                source_bucket_name=source_bucket,
                source_blob_name=source_blob,
                dest_bucket_name=bucket_name,
                dest_folder=PHOTOSHOOT_INPUT_FOLDER,
                new_filename_stem="product_input",
            )

        if not input_image_gcs_uri:
            raise HTTPException(
                status_code=400, detail="Could not obtain GCS URI for the input image."
            )

        # Derive the blob name from the GCS URI for downloading
        processed_image_blob_name = input_image_gcs_uri.replace(
            f"gs://{bucket_name}/", ""
        )

        # Download image bytes from GCS for Gemini
        storage_client = storage.Client()
        img_bucket = storage_client.bucket(bucket_name)
        blob = img_bucket.blob(processed_image_blob_name)
        if not blob.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Processed input image not found in GCS: {input_image_gcs_uri}",
            )

        image_bytes = blob.download_as_bytes()

        # Determine mime type for Gemini (Pydantic model ensures request.mime_type is valid if base64)
        # If GCS URI was given, try to get content type from blob, else fallback or require it.
        actual_mime_type = (
            request.mime_type.value if request.mime_type else blob.content_type
        )
        if not actual_mime_type:
            # Attempt to guess or raise error if essential and not found
            # For now, rely on it being set if base64, or GCS metadata
            raise HTTPException(
                status_code=400,
                detail=f"Could not determine MIME type for image at {input_image_gcs_uri}. Please provide if using GCS URI without clear content type.",
            )

        service_call_args = {
            "image_bytes": image_bytes,
            "mime_type": actual_mime_type,
            "gemini_model_name": request.gemini_model,
        }
        if request.gemini_prompt:
            service_call_args["gemini_prompt"] = request.gemini_prompt

        suggested_prompt_str = photoshoot_service.generate_product_background_prompt(
            **service_call_args
        )

        return ProductPhotoshootPromptResponse(
            input_image_gcs_uri=input_image_gcs_uri,
            suggested_prompt=suggested_prompt_str,
        )

    except ValueError as e:  # Pydantic validation or other value errors
        raise HTTPException(status_code=400, detail=str(e))
    except (VertexAIError, SignedUrlError, IOError) as e:
        error_detail = e.details if hasattr(e, "details") and e.details else str(e)
        raise HTTPException(status_code=500, detail=error_detail)
    except Exception as e:
        print(
            f"Unexpected error in /product-photoshoot/suggest-prompt: {type(e).__name__} - {str(e)}"
        )
        raise HTTPException(
            status_code=500, detail=f"An unexpected error occurred: {str(e)}"
        )


@router.post(
    "/product-photoshoot/generate-image",
    response_model=ProductPhotoshootGenerateResponse,
)
async def generate_product_photoshoot_image(request: ProductPhotoshootGenerateRequest):
    gcp_project_id = os.environ.get("GCP_PROJECT_ID")
    gcp_location = os.environ.get("GCP_LOCATION")
    if not gcp_project_id or not gcp_location:
        raise HTTPException(
            status_code=500, detail="GCP_PROJECT_ID or GCP_LOCATION not configured."
        )
    # get_photoshoot_bucket_name is undefined so I'm using GCS_BUCKET_NAME directly for now. Pls make changes if needed.
    # output_bucket_name = get_photoshoot_bucket_name()
    output_bucket_name = os.environ.get("GCS_BUCKET_NAME")
    # photoshoot_generated_folder_path = PHOTOSHOOT_GENERATED_FOLDER

    # Validate input_image_gcs_uri is from the correct bucket and folder
    expected_prefix = f"gs://{output_bucket_name}/{PHOTOSHOOT_INPUT_FOLDER}/"
    if not request.input_image_gcs_uri.startswith(expected_prefix):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid input_image_gcs_uri. Must be an image from the '{PHOTOSHOOT_INPUT_FOLDER}' directory.",
        )

    try:
        generated_image_details_list = (
            photoshoot_service.generate_photoshoot_image_imagen3(
                input_image_gcs_uri=request.input_image_gcs_uri,
                prompt=request.prompt,
                num_images=request.number_of_images,
                aspect_ratio=(
                    request.aspect_ratio.value if request.aspect_ratio else "1:1"
                ),  # Pass enum value
                operation_mode=(
                    request.operation_mode.value
                    if request.operation_mode
                    else "background_swap"
                ),  # Pass enum value
                output_mime_type=(
                    request.output_mime_type.value
                    if request.output_mime_type
                    else "image/png"
                ),
                output_bucket_name=output_bucket_name,
                output_folder=PHOTOSHOOT_GENERATED_FOLDER,
                project_id=gcp_project_id,
                location=gcp_location,
            )
        )

        response_images = []
        for gcs_uri, filename in generated_image_details_list:
            # Blob name for generated image is path after bucket
            blob_name = gcs_uri.replace(f"gs://{output_bucket_name}/", "")
            signed_url = generate_signed_url(output_bucket_name, blob_name)
            response_images.append(
                GeneratedImageDetail(gcs_uri=gcs_uri, signed_url=signed_url)
            )

        if not response_images:
            raise HTTPException(
                status_code=500, detail="Image generation failed to produce any images."
            )

        return ProductPhotoshootGenerateResponse(
            input_image_gcs_uri=request.input_image_gcs_uri,
            generated_images=response_images,
            prompt_used=request.prompt,
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except (VertexAIError, SignedUrlError, IOError) as e:
        error_detail = e.details if hasattr(e, "details") and e.details else str(e)
        raise HTTPException(status_code=500, detail=error_detail)
    except Exception as e:
        print(
            f"Unexpected error in /product-photoshoot/generate-image: {type(e).__name__} - {str(e)}"
        )
        raise HTTPException(
            status_code=500, detail=f"An unexpected error occurred: {str(e)}"
        )
