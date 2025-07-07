from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import Response, RedirectResponse
import os
from pydantic import BaseModel
from .gcs_utils import get_image_from_gcs, generate_signed_url
from .image_generation import (
    generate_image_imagen, 
    IMAGEN_MODELS, 
    SUPPORTED_ASPECT_RATIOS, 
    SUPPORTED_SAFETY_FILTER_LEVELS,
    SUPPORTED_PERSON_GENERATION,
    SUPPORTED_MIME_TYPES,
    VirtualTryOnRequest,
    VirtualTryOnResponse,
    ImageResponse,
    VtonParameters,
    generate_virtual_try_on_image
)
from .gcs_utils import upload_base64_to_gcs # For uploading input images if provided as base64
from .utils import VertexAIError, SignedUrlError
from enum import Enum
from . import brand_kit as bk
import uuid # For generating unique filenames if needed (though upload_base64_to_gcs handles this)

router = APIRouter()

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
    seed: int = None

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
    except SignedUrlError as e:
        if "not found" in str(e).lower():
            raise HTTPException(status_code=404, detail=str(e))
        raise HTTPException(status_code=500, detail={"message": str(e), "details": e.details})
    
    raise HTTPException(status_code=404, detail="Image not found or failed to generate signed URL")

@router.post("/generate-image")
def generate_image_route(request: GenerateImageRequest):
    bucket_name = os.environ.get("GCS_BUCKET_NAME")

    if not bucket_name:
        raise HTTPException(status_code=500, detail="GCS_BUCKET_NAME not set")

    results = []
    if request.model not in IMAGEN_MODELS:
        raise HTTPException(status_code=400, detail=f"Invalid model specified. Use one of {list(IMAGEN_MODELS.keys())}")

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
            seed=request.seed
        )
        for image_filename, gcs_uri in image_data_list:
            blob_name = f"generated-images/{image_filename}"
            signed_url = generate_signed_url(bucket_name, blob_name)
            results.append({
                "image_url": f"/images/{image_filename}",
                "gcs_uri": gcs_uri,
                "signed_url": signed_url
            })
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except (VertexAIError, SignedUrlError) as e:
        raise HTTPException(status_code=500, detail=e.details if hasattr(e, 'details') else str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate image: {str(e)}")

    if results:
        return {"generated_images": results}
    else:
        raise HTTPException(status_code=500, detail="Failed to generate image")

@router.post("/brand-kits", response_model=bk.BrandKit)
def create_brand_kit_route(brand_kit: bk.BrandKitCreate):
    try:
        return bk.create_brand_kit(brand_kit)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

@router.get("/brand-kits/{brand_kit_id}", response_model=bk.BrandKit)
def get_brand_kit_route(brand_kit_id: str):
    brand_kit = bk.get_brand_kit(brand_kit_id)
    if not brand_kit:
        raise HTTPException(status_code=404, detail="Brand kit not found")
    return brand_kit

@router.get("/brand-kits", response_model=list[bk.BrandKit])
def get_all_brand_kits_route():
    return bk.get_all_brand_kits()

@router.put("/brand-kits/{brand_kit_id}", response_model=bk.BrandKit)
def update_brand_kit_route(brand_kit_id: str, brand_kit_update: bk.BrandKitCreate):
    # The id is now sourced from the url and the body is a create model
    full_brand_kit = bk.BrandKit(id=brand_kit_id, **brand_kit_update.model_dump())
    updated_kit = bk.update_brand_kit(brand_kit_id, full_brand_kit)
    if not updated_kit:
        raise HTTPException(status_code=404, detail="Brand kit not found")
    return updated_kit

@router.delete("/brand-kits/{brand_kit_id}")
def delete_brand_kit_route(brand_kit_id: str):
    if not bk.delete_brand_kit(brand_kit_id):
        raise HTTPException(status_code=404, detail="Brand kit not found")
    return {"message": "Brand kit deleted successfully"}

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
        # Upload person image if base64 is provided
        if request.person_image.base64:
            if not request.person_image.mime_type:
                raise HTTPException(status_code=400, detail="person_image.mime_type is required if base64 is provided.")
            # Let upload_base64_to_gcs handle unique name generation in vton-inputs/
            _, person_image_gcs_uri = upload_base64_to_gcs(
                bucket_name,
                request.person_image.base64,
                mime_type=request.person_image.mime_type
            )
            # Store original image details for response
            person_signed_url = generate_signed_url(bucket_name, person_image_gcs_uri.replace(f"gs://{bucket_name}/", ""))
            response_data.original_person_image = ImageResponse(gcs_uri=person_image_gcs_uri, signed_url=person_signed_url)


        # Upload product image if base64 is provided
        if request.product_image.base64:
            if not request.product_image.mime_type:
                raise HTTPException(status_code=400, detail="product_image.mime_type is required if base64 is provided.")
            _, product_image_gcs_uri = upload_base64_to_gcs(
                bucket_name,
                request.product_image.base64,
                mime_type=request.product_image.mime_type
            )
            product_signed_url = generate_signed_url(bucket_name, product_image_gcs_uri.replace(f"gs://{bucket_name}/", ""))
            response_data.original_product_image = ImageResponse(gcs_uri=product_image_gcs_uri, signed_url=product_signed_url)

        # Ensure GCS URIs are present before calling VTON service
        if not person_image_gcs_uri or not product_image_gcs_uri:
            raise HTTPException(status_code=400, detail="Could not obtain GCS URIs for person or product image.")

        # Prepare VTON parameters
        vton_params = VtonParameters(
            sampleCount=request.sample_count,
            baseSteps=request.base_steps,
            seed=request.seed,
            safetySetting=request.safety_setting,
            personGeneration=request.person_generation,
            addWatermark=request.add_watermark
        )

        generated_gcs_uris = await generate_virtual_try_on_image(
            person_image_gcs_uri=person_image_gcs_uri,
            person_image_mime_type=person_image_mime_type, # Pass mime_type from request
            product_image_gcs_uri=product_image_gcs_uri,
            product_image_mime_type=product_image_mime_type, # Pass mime_type from request
            params=vton_params
        )

        for gcs_uri in generated_gcs_uris:
            # The gcs_uri from generate_virtual_try_on_image is complete, e.g. "gs://bucket/path/image.png"
            # For generate_signed_url, we need the blob_name, which is "path/image.png"
            blob_name = gcs_uri.replace(f"gs://{bucket_name}/", "")
            signed_url = generate_signed_url(bucket_name, blob_name)
            response_data.generated_images.append(ImageResponse(gcs_uri=gcs_uri, signed_url=signed_url))

    except ValueError as e: # Catches Pydantic validation errors and others
        raise HTTPException(status_code=400, detail=str(e))
    except (VertexAIError, SignedUrlError, IOError) as e: # IOError for GCS upload failures
        error_detail = e.details if hasattr(e, 'details') and e.details else str(e)
        raise HTTPException(status_code=500, detail=error_detail)
    except Exception as e:
        # Log the exception for debugging
        print(f"Unexpected error in /virtual-try-on: {type(e).__name__} - {str(e)}")
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {str(e)}")

    if not response_data.generated_images and not (response_data.original_person_image or response_data.original_product_image) :
         raise HTTPException(status_code=500, detail="VTON processing failed to produce images and no input images were uploaded.")

    return response_data