from fastapi import APIRouter, HTTPException
import os
from typing import Optional, List
from pydantic import BaseModel, Field, model_validator
from .gcs_utils import (
    generate_signed_url,
    upload_base64_to_gcs,
    copy_gcs_object_and_get_new_uri,
)
from .image_generation import (
    generate_image_imagen,
    IMAGEN_MODELS,
    VirtualTryOnRequest,
    VirtualTryOnResponse,
    ImageResponse,
    VtonParameters,
    generate_virtual_try_on_image,
)

from .audio_generation import generate_audio_tts, DEFAULT_TTS_VOICE
from fastapi import Depends
from .utils import VertexAIError, SignedUrlError
from enum import Enum
from . import brand_kit as bk
from . import video_generation as vg
from .photoshoot_models import (
    ProductPhotoshootPromptRequest,
    ProductPhotoshootPromptResponse,
    ProductPhotoshootGenerateRequest,
    ProductPhotoshootGenerateResponse,
    GeneratedImageDetail,
)
from . import photoshoot_service  # Import the new service
from google.cloud import firestore, storage
from . import db
import uuid
import requests
import google.auth
import google.auth.transport.requests
import json
from . import ad_generation_service
from . import scene_generation_service as sgs
from . import vton_service as vton_s
from . import product_recontext_service as recontext_s
from . import audio_generation_service as ags
from . import models_service as ms

# Import Vertex AI SDK

from .prompts import DEFAULT_AD_PROMPT_WITH_URL, DEFAULT_AD_PROMPT_WITHOUT_URL

router = APIRouter()

# --- Global Folder Constants ---
PHOTOSHOOT_INPUT_FOLDER = "photoshoot-inputs"
PHOTOSHOOT_GENERATED_FOLDER = "photoshoot-generated"
VTON_INPUT_FOLDER = "vton-inputs"
AUDIO_GENERATED_FOLDER = "audio-generated"

PRODUCT_RECONTEXT_INPUT_FOLDER = "product-recontext-inputs"
PRODUCT_RECONTEXT_GENERATED_FOLDER = "product-recontext-generated"
# --- Model Imports ---

# For downloading image from GCS to pass bytes to Gemini


class ModelEnum(str, Enum):
    imagen4 = "imagen4"
    imagen4_ultra = "imagen4-ultra"
    imagen_fast = "imagen-fast"


class AspectRatioEnum(str, Enum):
    ratio_1x1 = "1:1"
    ratio_3x4 = "3:4"
    ratio_4x3 = "4:3"
    ratio_9x16 = "9:16"
    ratio_16x9 = "16:9"


class SafetyFilterEnum(str, Enum):
    block_low_and_above = "block_low_and_above"
    block_medium_and_above = "block_medium_and_above"
    block_only_high = "block_only_high"
    block_none = "block_none"


class PersonGenerationEnum(str, Enum):
    dont_allow = "dont_allow"
    allow_adult = "allow_adult"
    allow_all = "allow_all"


class MimeTypeEnum(str, Enum):
    png = "image/png"
    jpeg = "image/jpeg"


class GenerateImageRequest(BaseModel):
    prompt: str
    model: ModelEnum
    number_of_images: int = 1
    aspect_ratio: AspectRatioEnum = AspectRatioEnum.ratio_1x1
    negative_prompt: str = ""
    person_generation: PersonGenerationEnum = PersonGenerationEnum.allow_adult
    safety_filter_level: SafetyFilterEnum = SafetyFilterEnum.block_medium_and_above
    add_watermark: bool = True
    output_mime_type: MimeTypeEnum = MimeTypeEnum.png
    seed: Optional[int] = None


class GenerateAudioRequest(BaseModel):
    prompt: str
    negative_prompt: Optional[str] = None
    seed: int = 1
    sample_count: int = 1


class AudioResponse(BaseModel):
    gcs_uri: str
    signed_url: str


class GenerateTtsAudioRequest(BaseModel):
    text: str
    style: str
    voice_name: str = DEFAULT_TTS_VOICE


@router.get("/")
def home():
    return {"message": "Welcome to the GenMedia API!"}


@router.get("/images/{filename}")
def get_image(filename: str):
    """Returns a new signed URL for an existing image in the GCS bucket."""
    bucket_name = os.environ.get("GCS_BUCKET_NAME")
    if not bucket_name:
        raise HTTPException(status_code=500, detail="GCS_BUCKET_NAME not configured")

    blob_name = f"generated-images/{filename}"

    try:
        signed_url = generate_signed_url(bucket_name, blob_name)
        if signed_url:
            return {"signed_url": signed_url}
        else:
            raise HTTPException(status_code=404, detail="Image not found")
    except SignedUrlError as e:
        if "Image not found" in str(e):
            raise HTTPException(status_code=404, detail="Image not found")
        # Catching potential errors during signed URL generation, though the primary
        # check for existence is now handled by the absence of a returned URL.
        raise HTTPException(
            status_code=500, detail={"message": str(e), "details": e.details}
        )


@router.post("/generate-image")
def generate_image_route(request: GenerateImageRequest):
    bucket_name = os.environ.get("GCS_BUCKET_NAME")

    if not bucket_name:
        raise HTTPException(status_code=500, detail="GCS_BUCKET_NAME not set")

    results = []
    if request.model not in IMAGEN_MODELS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid model specified. Use one of {list(IMAGEN_MODELS.keys())}",
        )

    try:
        image_data_list = generate_image_imagen(
            prompt=request.prompt,
            bucket_name=bucket_name,
            model=request.model.value,
            number_of_images=request.number_of_images,
            aspect_ratio=request.aspect_ratio.value,
            negative_prompt=request.negative_prompt,
            person_generation=request.person_generation.value,
            safety_filter_level=request.safety_filter_level.value,
            add_watermark=request.add_watermark,
            output_mime_type=request.output_mime_type.value,
            seed=request.seed,
        )
        for image_filename, gcs_uri in image_data_list:
            blob_name = f"generated-images/{image_filename}"
            signed_url = generate_signed_url(bucket_name, blob_name)
            results.append(
                {
                    "image_url": f"/images/{image_filename}",
                    "gcs_uri": gcs_uri,
                    "signed_url": signed_url,
                }
            )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except (VertexAIError, SignedUrlError) as e:
        raise HTTPException(
            status_code=500, detail=e.details if hasattr(e, "details") else str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to generate image: {str(e)}"
        )

    if results:
        return {"generated_images": results}
    else:
        raise HTTPException(status_code=500, detail="Failed to generate image")


@router.post("/generate-tts-audio")
def generate_audio_route(request: GenerateTtsAudioRequest):
    bucket_name = os.environ.get("GCS_BUCKET_NAME")
    if not bucket_name:
        raise HTTPException(status_code=500, detail="GCS_BUCKET_NAME not set")

    try:
        audio_filename, gcs_uri = generate_audio_tts(
            text_to_speak=request.text,
            style=request.style,
            bucket_name=bucket_name,
            voice_name=request.voice_name,
        )

        blob_name = f"generated-audio/{audio_filename}"
        # Per requirements, returning a public URL instead of a signed URL.
        # The GCS bucket must be publicly accessible for this to work.
        public_url = f"https://storage.googleapis.com/{bucket_name}/{blob_name}"

        return {
            "audio_url": f"/audio/{audio_filename}",
            "gcs_uri": gcs_uri,
            "signed_url": public_url,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except VertexAIError as e:
        raise HTTPException(
            status_code=500, detail=e.details if hasattr(e, "details") else str(e)
        )
    except SignedUrlError as e:
        raise HTTPException(
            status_code=500, detail={"message": str(e), "details": e.details}
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to generate audio: {str(e)}"
        )


@router.get("/audio/{filename}")
def get_audio(filename: str):
    """Returns a new signed URL for an existing audio file in the GCS bucket."""
    bucket_name = os.environ.get("GCS_BUCKET_NAME")
    if not bucket_name:
        raise HTTPException(status_code=500, detail="GCS_BUCKET_NAME not configured")

    blob_name = f"generated-audio/{filename}"

    try:
        signed_url = generate_signed_url(bucket_name, blob_name)
        if signed_url:
            return {"signed_url": signed_url}
    except SignedUrlError as e:
        if "not found" in str(e).lower():
            raise HTTPException(status_code=404, detail=str(e))
        raise HTTPException(
            status_code=500, detail={"message": str(e), "details": e.details}
        )


@router.post("/audio-generation", response_model=List[AudioResponse])
def audio_generation_route(request: GenerateAudioRequest):
    """
    Generate audio using the Lyria model.
    """
    bucket_name = os.environ.get("GCS_BUCKET_NAME")
    if not bucket_name:
        raise HTTPException(status_code=500, detail="GCS_BUCKET_NAME not configured")

    try:
        audio_data_list = ags.generate_audio_lyria(
            prompt=request.prompt,
            negative_prompt=request.negative_prompt,
            seed=request.seed,
            sample_count=request.sample_count,
        )

        results = []
        for i, audio_base64 in enumerate(audio_data_list):
            _, gcs_uri = upload_base64_to_gcs(
                bucket_name=bucket_name,
                base64_string=audio_base64,
                desired_blob_name=f"{AUDIO_GENERATED_FOLDER}/{uuid.uuid4()}.wav",
                default_folder=AUDIO_GENERATED_FOLDER,
                mime_type="audio/wav",
            )
            blob_name = gcs_uri.replace(f"gs://{bucket_name}/", "")
            signed_url = generate_signed_url(bucket_name, blob_name)
            results.append(AudioResponse(gcs_uri=gcs_uri, signed_url=signed_url))

        return results

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except (VertexAIError, SignedUrlError) as e:
        raise HTTPException(
            status_code=500, detail=e.details if hasattr(e, "details") else str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"An unexpected error occurred: {str(e)}"
        )


@router.post("/brand-kits/team/{team_id}", response_model=bk.BrandKitSuccessResponse)
def create_brand_kit_route(
    team_id: str,
    brand_kit: bk.BrandKitCreate,
    db_client: firestore.Client = Depends(db.get_db),
):
    try:
        created_kit = bk.create_brand_kit(team_id, brand_kit, db_client)
        return bk.BrandKitSuccessResponse(
            success=True, payload=bk.BrandKitSuccessPayload(id=created_kit.id)
        )
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/brand-kits/{brand_kit_id}/team/{team_id}", response_model=bk.BrandKit)
def get_brand_kit_route(
    team_id: str,
    brand_kit_id: str,
    db_client: firestore.Client = Depends(db.get_db),
):
    brand_kit = bk.get_brand_kit(team_id, brand_kit_id, db_client)
    if not brand_kit:
        raise HTTPException(status_code=404, detail="Brand kit not found")
    return brand_kit


@router.get("/brand-kits/team/{team_id}", response_model=list[bk.BrandKit])
def get_all_brand_kits_route(
    team_id: str, db_client: firestore.Client = Depends(db.get_db)
):
    return bk.get_all_brand_kits(team_id, db_client)


@router.put(
    "/brand-kits/{brand_kit_id}/team/{team_id}",
    response_model=bk.BrandKitSuccessResponse,
)
def update_brand_kit_route(
    team_id: str,
    brand_kit_id: str,
    brand_kit_update: bk.BrandKitCreate,
    db_client: firestore.Client = Depends(db.get_db),
):
    # The id is now sourced from the url and the body is a create model
    full_brand_kit = bk.BrandKit(id=brand_kit_id, **brand_kit_update.model_dump())
    updated_kit = bk.update_brand_kit(team_id, brand_kit_id, full_brand_kit, db_client)
    if not updated_kit:
        raise HTTPException(status_code=404, detail="Brand kit not found")
    return bk.BrandKitSuccessResponse(
        success=True, payload=bk.BrandKitSuccessPayload(id=updated_kit.id)
    )


@router.delete("/brand-kits/{brand_kit_id}/team/{team_id}")
def delete_brand_kit_route(
    team_id: str,
    brand_kit_id: str,
    db_client: firestore.Client = Depends(db.get_db),
):
    if not bk.delete_brand_kit(team_id, brand_kit_id, db_client):
        raise HTTPException(status_code=404, detail="Brand kit not found")
    return {"message": "Brand kit deleted successfully"}


@router.post("/brand-kits/extract-from-url", response_model=bk.ExtractedBrandInfo)
async def extract_brand_kit_from_url(request: bk.BrandKitExtractRequest):
    """
    Analyzes a website URL with Gemini AI to extract brand information like
    colors and fonts, which can be used to pre-fill a new brand kit.
    """
    gcp_project_id = os.environ.get("GCP_PROJECT_ID")
    gcp_location = os.environ.get("GCP_LOCATION")

    if not gcp_project_id or not gcp_location:
        raise HTTPException(
            status_code=500,
            detail="GCP_PROJECT_ID or GCP_LOCATION not configured for Gemini.",
        )

    try:
        extracted_info = await bk.extract_brand_info_from_url(
            url=str(request.url),
            gemini_model_name=request.gemini_model,
            project_id=gcp_project_id,
            location=gcp_location,
            system_prompt=request.gemini_prompt,
        )
        return extracted_info
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(
            f"Unexpected error in /brand-kits/extract-from-url: {type(e).__name__} - {str(e)}"
        )
        raise HTTPException(
            status_code=500, detail=f"An unexpected error occurred: {str(e)}"
        )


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


# --- Product Photoshoot Endpoints ---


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


@router.post("/scene-generation", response_model=sgs.SceneGenerationResponse)
async def scene_generation_route(request: sgs.SceneGenerationRequest):
    """
    Generate a series of scenes for a video ad.
    """
    gcp_project_id = os.environ.get("GCP_PROJECT_ID")
    gcp_location = os.environ.get("GCP_LOCATION")
    if not gcp_project_id or not gcp_location:
        raise HTTPException(
            status_code=500,
            detail="GCP_PROJECT_ID or GCP_LOCATION not configured for Gemini.",
        )

    try:
        scenes = await sgs.generate_scenes(
            ad_description=request.ad_description,
            number_of_scenes=request.number_of_scenes,
            theme=request.theme,
            gemini_model_name=request.gemini_model,
            system_prompt=request.system_prompt,
            aspect_ratio=request.aspect_ratio,
            generate_image=request.generate_image,
            project_id=gcp_project_id,
            location=gcp_location,
        )
        return scenes
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"Unexpected error in /scene-generation: {type(e).__name__} - {str(e)}")
        raise HTTPException(
            status_code=500, detail=f"An unexpected error occurred: {str(e)}"
        )


# --- Ad Generation Models ---


class AdGenerationPromptRequest(BaseModel):
    prompt: str = Field(..., description="User's initial prompt for the ad.")
    brand_kit_id: Optional[str] = Field(
        None,
        description="ID of the brand kit to use for guidelines and website analysis.",
    )
    gemini_model: str = Field(
        "gemini-2.5-flash", description="Gemini model to use for prompt generation."
    )
    gemini_prompt_with_url: str = Field(
        default=DEFAULT_AD_PROMPT_WITH_URL,
        description="Instructional prompt template for Gemini when a website URL is available for analysis. Must include {brand_guidelines} and {analysis_url} placeholders.",
    )
    gemini_prompt_without_url: str = Field(
        default=DEFAULT_AD_PROMPT_WITHOUT_URL,
        description="Instructional prompt template for Gemini when only brand kit data (no URL) is available. Must include {brand_guidelines} placeholder.",
    )


class AdGenerationPromptResponse(BaseModel):
    brand_kit_id: Optional[str] = Field(None, description="ID of the brand kit used.")
    url_analyzed: Optional[str] = Field(
        None,
        description="Website URL from the brand kit that was analyzed (if available).",
    )
    original_prompt: str = Field(..., description="User's original prompt.")
    enhanced_prompt: str = Field(
        ..., description="Enhanced prompt following brand guidelines."
    )
    brand_kit_name: Optional[str] = Field(
        None, description="Name of the brand kit used."
    )


@router.post("/ad-generation/suggest-prompt", response_model=AdGenerationPromptResponse)
async def suggest_ad_prompt(request: AdGenerationPromptRequest):
    """
    Generate an enhanced ad prompt using brand kit guidelines and website analysis with Gemini AI.
    """
    brand_kit = None
    if request.brand_kit_id:
        brand_kit = bk.get_brand_kit(request.brand_kit_id)
        if not brand_kit:
            raise HTTPException(
                status_code=404,
                detail=f"Brand kit with ID '{request.brand_kit_id}' not found",
            )

    gcp_project_id = os.environ.get("GCP_PROJECT_ID")
    gcp_location = os.environ.get("GCP_LOCATION")

    if not gcp_project_id or not gcp_location:
        raise HTTPException(
            status_code=500,
            detail="GCP_PROJECT_ID or GCP_LOCATION not configured for Gemini.",
        )
    try:
        enhanced_prompt = (
            ad_generation_service.generate_ad_prompt_with_brand_guidelines(
                user_prompt=request.prompt,
                brand_kit=brand_kit,
                gemini_model_name=request.gemini_model,
                project_id=gcp_project_id,
                location=gcp_location,
                prompt_template_with_url=request.gemini_prompt_with_url,
                prompt_template_without_url=request.gemini_prompt_without_url,
            )
        )

        return AdGenerationPromptResponse(
            brand_kit_id=request.brand_kit_id,
            url_analyzed=brand_kit.web_source if brand_kit else None,
            original_prompt=request.prompt,
            enhanced_prompt=enhanced_prompt,
            brand_kit_name=brand_kit.name if brand_kit else None,
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(
            f"Unexpected error in /ad-generation/suggest-prompt: {type(e).__name__} - {str(e)}"
        )
        raise HTTPException(
            status_code=500, detail=f"An unexpected error occurred: {str(e)}"
        )


# --- Video Generation Endpoints ---


@router.post(
    "/video-generation/team/{team_id}", response_model=vg.VideoGenerationJobResponse
)
def create_video_generation_route(team_id: str, request: vg.VideoGenerationRequest):
    """
    Starts a new text-to-video generation job for a team for a team.
    """
    try:
        job = vg.generate_video(team_id, request)
        return job
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except VertexAIError as e:
        raise HTTPException(
            status_code=500, detail=e.details if hasattr(e, "details") else str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to start video generation job: {str(e)}"
        )


@router.get(
    "/video-generation/team/{team_id}",
    response_model=vg.PaginatedVideoJobsResponse,
)
def get_all_video_jobs_route(
    team_id: str, page_size: int = 10, page_token: Optional[str] = None
):
    """
    Lists all video generation jobs for a team.
    """
    return vg.get_all_video_jobs(team_id, page_size=page_size, page_token=page_token)


@router.get(
    "/video-generation/{job_id}/team/{team_id}",
    response_model=vg.VideoGenerationJobResponse,
)
def get_video_job_route(job_id: str, team_id: str):
    """
    Gets the status of a specific video generation job for a team.
    If the job is still processing, it will check for an update from the backend operation.
    """
    job = vg.check_and_update_job_status(team_id, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Video generation job not found")
    return job


# --- Product Recontextualization Models ---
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


# --- Product Recontextualization Endpoint ---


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
                input_signed_url = generate_signed_url(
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
                input_signed_url = generate_signed_url(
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

                    generated_signed_url = generate_signed_url(gcs_bucket, gcs_blob)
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


# --- VTO Models Endpoints ---


@router.post("/models/save/team/{team_id}", response_model=ms.ModelSaveSuccessResponse)
def save_model_route(
    team_id: str,
    request: ms.ModelSaveRequest,
    db_client: firestore.Client = Depends(db.get_db),
):
    """
    Saves a VTO model to Firestore for a specific team.
    """
    try:
        saved_model = ms.save_model(team_id, request, db_client)
        return ms.ModelSaveSuccessResponse(
            success=True, payload=ms.ModelSaveSuccessPayload(id=saved_model.id)
        )
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save model: {str(e)}")


@router.get("/models/team/{team_id}", response_model=ms.AllModelsResponse)
def get_all_saved_models_route(
    team_id: str, db_client: firestore.Client = Depends(db.get_db)
):
    """
    Retrieves all saved VTO models for a specific team.
    """
    try:
        return ms.get_all_saved_models(team_id, db_client)
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to retrieve models: {str(e)}"
        )
