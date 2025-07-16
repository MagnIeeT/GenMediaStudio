from fastapi import APIRouter, HTTPException, Depends
from ..gcs_utils import (
    generate_signed_url,
    upload_base64_to_gcs,
    copy_gcs_object_and_get_new_uri,
    SignedUrlError,
)
from ..image_generation import (
    VirtualTryOnRequest,
    VirtualTryOnResponse,
    ImageResponse,
    VtonParameters,
    generate_virtual_try_on_image,
)
from ..utils import VertexAIError
from .. import vton_service as vton_s
from .. import db
from google.cloud import firestore
import os

router = APIRouter()

VTON_INPUT_FOLDER = "vton-inputs"


@router.post("/virtual-try-on", response_model=VirtualTryOnResponse)
async def virtual_try_on_route(request: VirtualTryOnRequest):
    bucket_name = os.environ.get("GCS_BUCKET_NAME")
    if not bucket_name:
        raise HTTPException(status_code=500, detail="GCS_BUCKET_NAME not configured")
    person_image_gcs_uri = request.person_image.gcs_uri
    person_image_mime_type = request.person_image.mime_type
    product_image_gcs_uri = request.product_image.gcs_uri
    product_image_mime_type = request.product_image.mime_type

    response_data = VirtualTryOnResponse(generated_images=[])

    try:
        # --- Handle Person Image ---
        if request.person_image.base64:
            if not person_image_mime_type:
                raise HTTPException(
                    status_code=400,
                    detail="person_image.mime_type is required for base64 upload",
                )
            # Let upload_base64_to_gcs handle unique name generation in vton-inputs/
            _, person_image_gcs_uri = upload_base64_to_gcs(
                bucket_name=bucket_name,
                base64_string=request.person_image.base64,
                default_folder=VTON_INPUT_FOLDER,
                mime_type=request.person_image.mime_type,
            )
            if not person_image_gcs_uri:
                raise HTTPException(
                    status_code=500, detail="Failed to upload person image"
                )
            # Store original image details for response
            person_signed_url = generate_signed_url(
                bucket_name, person_image_gcs_uri.replace(f"gs://{bucket_name}/", "")
            )
            response_data.original_person_image = ImageResponse(
                gcs_uri=person_image_gcs_uri, signed_url=person_signed_url
            )
        elif request.person_image.gcs_uri:
            source_person_bucket = request.person_image.gcs_uri.split("/")[2]
            source_person_blob = "/".join(request.person_image.gcs_uri.split("/")[3:])
            person_image_gcs_uri, new_person_filename = copy_gcs_object_and_get_new_uri(
                source_bucket_name=source_person_bucket,
                source_blob_name=source_person_blob,
                dest_bucket_name=bucket_name,  # Assuming same bucket for inputs
                dest_folder=VTON_INPUT_FOLDER,
                new_filename_stem="person",
            )
            person_blob_name = person_image_gcs_uri.replace(f"gs://{bucket_name}/", "")
            person_signed_url = generate_signed_url(bucket_name, person_blob_name)
            response_data.original_person_image = ImageResponse(
                gcs_uri=person_image_gcs_uri, signed_url=person_signed_url
            )

        # Upload product image if base64 is provided
        if request.product_image.base64:
            if not product_image_mime_type:
                raise HTTPException(
                    status_code=400,
                    detail="product_image.mime_type is required for base64 upload",
                )
            _, product_image_gcs_uri = upload_base64_to_gcs(
                bucket_name=bucket_name,
                base64_string=request.product_image.base64,
                default_folder=VTON_INPUT_FOLDER,
                mime_type=request.product_image.mime_type,
            )
        elif request.product_image.gcs_uri:
            source_product_bucket = request.product_image.gcs_uri.split("/")[2]
            source_product_blob = "/".join(request.product_image.gcs_uri.split("/")[3:])
            product_image_gcs_uri, new_product_filename = (
                copy_gcs_object_and_get_new_uri(
                    source_bucket_name=source_product_bucket,
                    source_blob_name=source_product_blob,
                    dest_bucket_name=bucket_name,  # Assuming same bucket for inputs
                    dest_folder=VTON_INPUT_FOLDER,
                    new_filename_stem="product",
                )
            )

            product_blob_name = product_image_gcs_uri.replace(
                f"gs://{bucket_name}/", ""
            )
            product_signed_url = generate_signed_url(bucket_name, product_blob_name)
            response_data.original_product_image = ImageResponse(
                gcs_uri=product_image_gcs_uri, signed_url=product_signed_url
            )

        # Ensure GCS URIs are present before calling VTON service
        if not person_image_gcs_uri or not product_image_gcs_uri:
            raise HTTPException(
                status_code=400,
                detail="Could not obtain GCS URIs for person or product image.",
            )
        if not person_image_mime_type or not product_image_mime_type:
            raise HTTPException(
                status_code=400,
                detail="Could not obtain mime types for person or product image.",
            )

        # Prepare VTON parameters
        vton_params = VtonParameters(
            sampleCount=request.sample_count,
            baseSteps=request.base_steps,
            seed=request.seed,
            safetySetting=request.safety_setting,
            personGeneration=request.person_generation,
            addWatermark=request.add_watermark,
        )

        generated_gcs_uris = await generate_virtual_try_on_image(
            person_image_gcs_uri=person_image_gcs_uri,
            person_image_mime_type=person_image_mime_type,  # Pass mime_type from request
            product_image_gcs_uri=product_image_gcs_uri,
            product_image_mime_type=product_image_mime_type,  # Pass mime_type from request
            params=vton_params,
        )

        for gcs_uri in generated_gcs_uris:
            # The gcs_uri from generate_virtual_try_on_image is complete, e.g. "gs://bucket/path/image.png"
            # For generate_signed_url, we need the blob_name, which is "path/image.png"
            blob_name = gcs_uri.replace(f"gs://{bucket_name}/", "")
            signed_url = generate_signed_url(bucket_name, blob_name)
            response_data.generated_images.append(
                ImageResponse(gcs_uri=gcs_uri, signed_url=signed_url)
            )

    except ValueError as e:  # Catches Pydantic validation errors and others
        raise HTTPException(status_code=400, detail=str(e))
    except (
        VertexAIError,
        SignedUrlError,
        IOError,
    ) as e:  # IOError for GCS upload failures
        error_detail = e.details if hasattr(e, "details") and e.details else str(e)
        raise HTTPException(status_code=500, detail=error_detail)
    except Exception as e:
        # Log the exception for debugging
        print(f"Unexpected error in /virtual-try-on: {type(e).__name__} - {str(e)}")
        raise HTTPException(
            status_code=500, detail=f"An unexpected error occurred: {str(e)}"
        )

    if not response_data.generated_images and not (
        response_data.original_person_image or response_data.original_product_image
    ):
        raise HTTPException(
            status_code=500,
            detail="VTON processing failed to produce images and no input images were uploaded.",
        )

    return response_data


@router.post(
    "/virtual-try-on/save/team/{team_id}", response_model=vton_s.VtonSaveSuccessResponse
)
def save_vton_result_route(
    team_id: str,
    request: vton_s.VtonSaveRequest,
    db_client: firestore.Client = Depends(db.get_db),
):
    """
    Saves a virtual try-on result to Firestore for a specific team.
    """
    try:
        saved_job = vton_s.save_vton_result(team_id, request, db_client)
        return vton_s.VtonSaveSuccessResponse(
            success=True, payload=vton_s.VtonSaveSuccessPayload(id=saved_job.id)
        )
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to save VTON result: {str(e)}"
        )


@router.get("/virtual-try-on/team/{team_id}", response_model=vton_s.AllVtonsResponse)
def get_all_saved_vtons_route(
    team_id: str, db_client: firestore.Client = Depends(db.get_db)
):
    """
    Retrieves all saved virtual try-on results for a specific team.
    """
    try:
        return vton_s.get_all_saved_vtons(team_id, db_client)
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to retrieve VTON results: {str(e)}"
        )


@router.get(
    "/virtual-try-on/{vton_id}/team/{team_id}", response_model=vton_s.VtonJobResponse
)
def get_saved_vton_route(
    team_id: str, vton_id: str, db_client: firestore.Client = Depends(db.get_db)
):
    """
    Retrieves a specific saved virtual try-on result for a team.
    """
    try:
        vton_job = vton_s.get_saved_vton(team_id, vton_id, db_client)
        if not vton_job:
            raise HTTPException(status_code=404, detail="VTON result not found")
        return vton_job
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to retrieve VTON result: {str(e)}"
        )
