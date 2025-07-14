from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import Response, RedirectResponse
import os
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional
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
from .gcs_utils import upload_base64_to_gcs, copy_gcs_object_and_get_new_uri # For uploading input images
from .utils import VertexAIError, SignedUrlError
from enum import Enum
from . import brand_kit as bk
import uuid
from . import video_generation as vg

router = APIRouter()


PHOTOSHOOT_INPUT_FOLDER = "photoshoot-inputs"
PHOTOSHOOT_GENERATED_FOLDER = "photoshoot-generated"
VTON_INPUT_FOLDER = "vton-inputs"

# --- Pydantic Enums (Shared or specific as needed) ---
# These are already in photoshoot_models.py, but if routes.py needs them directly
# for other request models or shared validation, they can be here or imported from a common app.enums.

# Example: from .photoshoot_models import AspectRatioEnum as PSApectRatioEnum # Alias if names conflict

# --- Helper Functions ---
def get_photoshoot_bucket_name():
    bucket_name = os.environ.get("PHOTOSHOOT_GCS_BUCKET_NAME")
    if not bucket_name:
        bucket_name = os.environ.get("GCS_BUCKET_NAME")
    if not bucket_name:
        raise HTTPException(status_code=500, detail="PHOTOSHOOT_GCS_BUCKET_NAME or GCS_BUCKET_NAME not configured.")
    return bucket_name

# --- Model Imports ---
from .photoshoot_models import (
    ProductPhotoshootPromptRequest,
    ProductPhotoshootPromptResponse,
    ProductPhotoshootGenerateRequest,
    ProductPhotoshootGenerateResponse,
    GeneratedImageDetail
)
from . import photoshoot_service # Import the new service

# For downloading image from GCS to pass bytes to Gemini
from google.cloud import storage
from io import BytesIO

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
        # --- Handle Person Image ---
        if request.person_image.base64:
            _, person_image_gcs_uri = upload_base64_to_gcs(
                bucket_name=bucket_name,
                base64_string=request.person_image.base64,
                default_folder=VTON_INPUT_FOLDER,
                mime_type=request.person_image.mime_type
            )
            # Store original image details for response
            person_blob_name = person_image_gcs_uri.replace(f"gs://{bucket_name}/", "")
            person_signed_url = generate_signed_url(bucket_name, person_blob_name)
            response_data.original_person_image = ImageResponse(gcs_uri=person_image_gcs_uri, signed_url=person_signed_url)
        elif request.person_image.gcs_uri:
            source_person_bucket = request.person_image.gcs_uri.split('/')[2]
            source_person_blob = '/'.join(request.person_image.gcs_uri.split('/')[3:])
            person_image_gcs_uri, new_person_filename = copy_gcs_object_and_get_new_uri(
                source_bucket_name=source_person_bucket,
                source_blob_name=source_person_blob,
                dest_bucket_name=bucket_name, # Assuming same bucket for inputs
                dest_folder=VTON_INPUT_FOLDER,
                new_filename_stem="person"
            )
            person_blob_name = person_image_gcs_uri.replace(f"gs://{bucket_name}/", "")
            person_signed_url = generate_signed_url(bucket_name, person_blob_name)
            response_data.original_person_image = ImageResponse(gcs_uri=person_image_gcs_uri, signed_url=person_signed_url)
        # person_image_mime_type is already set from request or defaults in Pydantic model

        # --- Handle Product Image ---
        if request.product_image.base64:
            _, product_image_gcs_uri = upload_base64_to_gcs(
                bucket_name=bucket_name,
                base64_string=request.product_image.base64,
                default_folder=VTON_INPUT_FOLDER,
                mime_type=request.product_image.mime_type
            )
            product_blob_name = product_image_gcs_uri.replace(f"gs://{bucket_name}/", "")
            product_signed_url = generate_signed_url(bucket_name, product_blob_name)
            response_data.original_product_image = ImageResponse(gcs_uri=product_image_gcs_uri, signed_url=product_signed_url)
        elif request.product_image.gcs_uri:
            source_product_bucket = request.product_image.gcs_uri.split('/')[2]
            source_product_blob = '/'.join(request.product_image.gcs_uri.split('/')[3:])
            product_image_gcs_uri, new_product_filename = copy_gcs_object_and_get_new_uri(
                source_bucket_name=source_product_bucket,
                source_blob_name=source_product_blob,
                dest_bucket_name=bucket_name, # Assuming same bucket for inputs
                dest_folder=VTON_INPUT_FOLDER,
                new_filename_stem="product"
            )
            product_blob_name = product_image_gcs_uri.replace(f"gs://{bucket_name}/", "")
            product_signed_url = generate_signed_url(bucket_name, product_blob_name)
            response_data.original_product_image = ImageResponse(gcs_uri=product_image_gcs_uri, signed_url=product_signed_url)
        # product_image_mime_type is already set from request or defaults in Pydantic model

        # Ensure GCS URIs are present before calling VTON service
        if not person_image_gcs_uri or not product_image_gcs_uri:
            # This condition should ideally be caught by Pydantic validation if fields are mandatory
            # or by the logic above not setting them.
            raise HTTPException(status_code=400, detail="Could not obtain GCS URIs for person or product image after processing inputs.")

        # Prepare VTON parameters
        vton_params = VtonParameters(
            sampleCount=request.sample_count,
            baseSteps=request.base_steps,
            seed=request.seed,
            safetySetting=request.safety_setting,
            personGeneration=request.person_generation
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


# --- Product Photoshoot Endpoints ---

@router.post("/product-photoshoot/suggest-prompt", response_model=ProductPhotoshootPromptResponse)
async def suggest_product_photoshoot_prompt(request: ProductPhotoshootPromptRequest):
    gcp_project_id = os.environ.get("GCP_PROJECT_ID")
    gcp_location = os.environ.get("GCP_LOCATION") # Required for Gemini client
    if not gcp_project_id or not gcp_location:
        raise HTTPException(status_code=500, detail="GCP_PROJECT_ID or GCP_LOCATION not configured for Gemini.")

    bucket_name = get_photoshoot_bucket_name()
    input_image_gcs_uri = None
    processed_image_blob_name = None # To store the path within the bucket

    try:
        if request.image_base64:
            _, input_image_gcs_uri = upload_base64_to_gcs(
                bucket_name=bucket_name,
                base64_string=request.image_base64,
                default_folder=PHOTOSHOOT_INPUT_FOLDER,
                mime_type=request.mime_type.value # Get value from Enum
            )
            processed_image_blob_name = input_image_gcs_uri.replace(f"gs://{bucket_name}/", "")

        elif request.image_gcs_uri:
            source_bucket = request.image_gcs_uri.split('/')[2]
            source_blob = '/'.join(request.image_gcs_uri.split('/')[3:])

            input_image_gcs_uri, new_filename = copy_gcs_object_and_get_new_uri(
                source_bucket_name=source_bucket,
                source_blob_name=source_blob,
                dest_bucket_name=bucket_name,
                dest_folder=PHOTOSHOOT_INPUT_FOLDER,
                new_filename_stem="product_input"
            )
            processed_image_blob_name = input_image_gcs_uri.replace(f"gs://{bucket_name}/", "")

        if not input_image_gcs_uri or not processed_image_blob_name:
             raise HTTPException(status_code=400, detail="Could not obtain GCS URI for the input image.")

        # Download image bytes from GCS for Gemini
        storage_client = storage.Client()
        img_bucket = storage_client.bucket(bucket_name)
        blob = img_bucket.blob(processed_image_blob_name)
        if not blob.exists():
            raise HTTPException(status_code=404, detail=f"Processed input image not found in GCS: {input_image_gcs_uri}")

        image_bytes = blob.download_as_bytes()

        # Determine mime type for Gemini (Pydantic model ensures request.mime_type is valid if base64)
        # If GCS URI was given, try to get content type from blob, else fallback or require it.
        actual_mime_type = request.mime_type.value if request.mime_type else blob.content_type
        if not actual_mime_type:
            # Attempt to guess or raise error if essential and not found
            # For now, rely on it being set if base64, or GCS metadata
             raise HTTPException(status_code=400, detail=f"Could not determine MIME type for image at {input_image_gcs_uri}. Please provide if using GCS URI without clear content type.")


        suggested_prompt_str = photoshoot_service.generate_product_background_prompt(
            image_bytes=image_bytes,
            mime_type=actual_mime_type,
            gemini_model_name=request.gemini_model
        )

        return ProductPhotoshootPromptResponse(
            input_image_gcs_uri=input_image_gcs_uri,
            suggested_prompt=suggested_prompt_str
        )

    except ValueError as e: # Pydantic validation or other value errors
        raise HTTPException(status_code=400, detail=str(e))
    except (VertexAIError, SignedUrlError, IOError) as e:
        error_detail = e.details if hasattr(e, 'details') and e.details else str(e)
        raise HTTPException(status_code=500, detail=error_detail)
    except Exception as e:
        print(f"Unexpected error in /product-photoshoot/suggest-prompt: {type(e).__name__} - {str(e)}")
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {str(e)}")


@router.post("/product-photoshoot/generate-image", response_model=ProductPhotoshootGenerateResponse)
async def generate_product_photoshoot_image(request: ProductPhotoshootGenerateRequest):
    gcp_project_id = os.environ.get("GCP_PROJECT_ID")
    gcp_location = os.environ.get("GCP_LOCATION")
    if not gcp_project_id or not gcp_location:
        raise HTTPException(status_code=500, detail="GCP_PROJECT_ID or GCP_LOCATION not configured.")

    output_bucket_name = get_photoshoot_bucket_name()

    # Validate input_image_gcs_uri is from the correct bucket and folder
    expected_prefix = f"gs://{output_bucket_name}/{PHOTOSHOOT_INPUT_FOLDER}/"
    if not request.input_image_gcs_uri.startswith(expected_prefix):
        raise HTTPException(status_code=400, detail=f"Invalid input_image_gcs_uri. Must be an image from the '{PHOTOSHOOT_INPUT_FOLDER}' directory.")

    try:
        generated_image_details_list = photoshoot_service.generate_photoshoot_image_imagen3(
            input_image_gcs_uri=request.input_image_gcs_uri,
            prompt=request.prompt,
            num_images=request.number_of_images,
            aspect_ratio=request.aspect_ratio.value if request.aspect_ratio else "1:1", # Pass enum value
            operation_mode=request.operation_mode.value if request.operation_mode else "background_swap", # Pass enum value
            output_mime_type=request.output_mime_type.value if request.output_mime_type else "image/png",
            output_bucket_name=output_bucket_name,
            output_folder=PHOTOSHOOT_GENERATED_FOLDER,
            project_id=gcp_project_id,
            location=gcp_location
        )

        response_images = []
        for gcs_uri, filename in generated_image_details_list:
            # Blob name for generated image is path after bucket
            blob_name = gcs_uri.replace(f"gs://{output_bucket_name}/", "")
            signed_url = generate_signed_url(output_bucket_name, blob_name)
            response_images.append(GeneratedImageDetail(gcs_uri=gcs_uri, signed_url=signed_url))

        if not response_images:
            raise HTTPException(status_code=500, detail="Image generation failed to produce any images.")

        return ProductPhotoshootGenerateResponse(
            input_image_gcs_uri=request.input_image_gcs_uri,
            generated_images=response_images,
            prompt_used=request.prompt
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except (VertexAIError, SignedUrlError, IOError) as e:
        error_detail = e.details if hasattr(e, 'details') and e.details else str(e)
        raise HTTPException(status_code=500, detail=error_detail)
    except Exception as e:
        print(f"Unexpected error in /product-photoshoot/generate-image: {type(e).__name__} - {str(e)}")
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {str(e)}")

# --- Ad Generation Models ---
class AdGenerationPromptRequest(BaseModel):
    prompt: str = Field(..., description="User's initial prompt for the ad")
    brand_kit_id: Optional[str] = Field(None, description="Optional ID of the brand kit to use for guidelines")
    url: Optional[HttpUrl] = Field(None, description="Optional website URL to analyze for brand insights")
    gemini_model: str = Field("gemini-2.0-flash-exp", description="Gemini model to use for prompt generation")

class AdGenerationPromptResponse(BaseModel):
    brand_kit_id: Optional[str] = Field(None, description="ID of the brand kit used (if any)")
    url: Optional[str] = Field(None, description="Website URL analyzed (if any)")
    original_prompt: str = Field(..., description="User's original prompt")
    enhanced_prompt: str = Field(..., description="Enhanced prompt following brand guidelines")
    brand_kit_name: Optional[str] = Field(None, description="Name of the brand kit used (if any)")

# --- Ad Generation Endpoints ---

@router.post("/ad-generation/suggest-prompt", response_model=AdGenerationPromptResponse)
async def suggest_ad_prompt(request: AdGenerationPromptRequest):
    """
    Generate an enhanced ad prompt using brand kit guidelines and/or website analysis with Gemini AI.
    """
    # Validate that at least one source is provided
    if not request.brand_kit_id and not request.url:
        raise HTTPException(
            status_code=400, 
            detail="Either 'brand_kit_id' or 'url' must be provided for prompt enhancement"
        )
    
    # Get the brand kit if provided
    brand_kit = None
    if request.brand_kit_id:
        brand_kit = bk.get_brand_kit(request.brand_kit_id)
        if not brand_kit:
            raise HTTPException(status_code=404, detail=f"Brand kit with ID '{request.brand_kit_id}' not found")
    
    gcp_project_id = os.environ.get("GCP_PROJECT_ID")
    gcp_location = os.environ.get("GCP_LOCATION")
    
    if not gcp_project_id or not gcp_location:
        raise HTTPException(status_code=500, detail="GCP_PROJECT_ID or GCP_LOCATION not configured for Gemini.")
    
    try:
        # Create the enhanced prompt using Gemini
        enhanced_prompt = await generate_ad_prompt_with_brand_guidelines(
            user_prompt=request.prompt,
            brand_kit=brand_kit,
            url=str(request.url) if request.url else None,
            gemini_model_name=request.gemini_model,
            project_id=gcp_project_id,
            location=gcp_location
        )
        
        return AdGenerationPromptResponse(
            brand_kit_id=request.brand_kit_id,
            url=str(request.url) if request.url else None,
            original_prompt=request.prompt,
            enhanced_prompt=enhanced_prompt,
            brand_kit_name=brand_kit.name if brand_kit else None
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"Unexpected error in /ad-generation/suggest-prompt: {type(e).__name__} - {str(e)}")
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {str(e)}")


async def generate_ad_prompt_with_brand_guidelines(
    user_prompt: str,
    brand_kit: bk.BrandKit = None,
    url: str = None,
    gemini_model_name: str = "gemini-2.0-flash-exp",
    project_id: str = "",
    location: str = ""
) -> str:
    """
    Use Gemini to enhance a user prompt with brand kit guidelines and/or website analysis for ad generation.
    Uses URL context tool to analyze websites for brand insights.
    """
    from google import genai
    from google.genai.types import Tool, GenerateContentConfig
    from google.genai import types
    
    # Determine the URL to analyze (brand kit website or provided URL)
    analysis_url = None
    if brand_kit and brand_kit.web_source:
        analysis_url = brand_kit.web_source
    elif url:
        analysis_url = url
    
    # Create brand guidelines if brand kit is provided
    brand_guidelines = ""
    if brand_kit:
        brand_guidelines = f"""
Brand Guidelines for {brand_kit.name}:
- Primary Color: {brand_kit.colors.primary_color}
- Secondary Color: {brand_kit.colors.secondary_color}
- Accent Color: {brand_kit.colors.accent_color}
- Font Family: {brand_kit.font_family}
- Logo Set Available: Horizontal (dark/light), Vertical (dark/light), Square (dark/light)
"""
        if brand_kit.web_source:
            brand_guidelines += f"- Brand Website: {brand_kit.web_source}"
    
    # Create system prompt based on available information
    if analysis_url:
        if brand_kit:
            # Both brand kit and URL available
            system_prompt = f"""You are an expert advertising creative director and prompt engineer. Your task is to enhance user prompts for AI image generation to create compelling advertisements that follow specific brand guidelines.

{brand_guidelines}

I have provided you with the brand's website URL {analysis_url}. Please analyze the website to understand:
1. The brand's visual style, design aesthetic, and overall tone
2. The brand's messaging, values, and target audience
3. The website's color scheme, typography, and visual elements
4. The brand's product/service positioning and unique selling points

Instructions:
1. Take the user's original prompt and enhance it to create a professional advertisement
2. Incorporate the brand colors naturally into the design description
3. Analyze the website's visual style and incorporate similar aesthetic elements
4. Reflect the brand's tone, messaging, and values from the website content
5. Suggest appropriate placement for the brand logo (specify which variant would work best)
6. Consider the font family and website typography for any text elements in the ad
7. Make the prompt detailed enough for an AI image generator to create a high-quality advertisement
8. Focus on composition, lighting, and visual hierarchy that matches the brand's website aesthetic
9. Ensure the final prompt will result in a cohesive brand-consistent advertisement that feels authentic to the brand

Return only the enhanced prompt - no explanations or additional text."""
            
            user_message = f"Original prompt: {user_prompt}\n\nPlease analyze the brand website {analysis_url} and enhance this prompt to create a brand-consistent advertisement following the guidelines above."
        else:
            # Only URL available, no brand kit
            system_prompt = f"""You are an expert advertising creative director and prompt engineer. Your task is to enhance user prompts for AI image generation to create compelling advertisements by analyzing a website to understand the brand.

I have provided you with a website URL {analysis_url}. Please analyze the website to understand:
1. The brand's visual style, design aesthetic, and overall tone
2. The brand's messaging, values, and target audience
3. The website's color scheme, typography, and visual elements
4. The brand's product/service positioning and unique selling points
5. Any brand colors, fonts, or logo styles visible on the site

Instructions:
1. Take the user's original prompt and enhance it to create a professional advertisement
2. Incorporate the brand colors and visual style from the website naturally into the design description
3. Reflect the brand's tone, messaging, and values from the website content
4. Suggest appropriate placement for any brand logos or text elements based on the site's design
5. Consider the website's typography for any text elements in the ad
6. Make the prompt detailed enough for an AI image generator to create a high-quality advertisement
7. Focus on composition, lighting, and visual hierarchy that matches the brand's website aesthetic
8. Ensure the final prompt will result in a cohesive brand-consistent advertisement that feels authentic to the brand

Return only the enhanced prompt - no explanations or additional text."""
            
            user_message = f"Original prompt: {user_prompt}\n\nPlease analyze the website {analysis_url} and enhance this prompt to create a brand-consistent advertisement following the guidelines above."
    else:
        # Only brand kit available, no website
        system_prompt = f"""You are an expert advertising creative director and prompt engineer. Your task is to enhance user prompts for AI image generation to create compelling advertisements that follow specific brand guidelines.

{brand_guidelines}

Instructions:
1. Take the user's original prompt and enhance it to create a professional advertisement
2. Incorporate the brand colors naturally into the design description
3. Suggest appropriate placement for the brand logo (specify which variant would work best)
4. Consider the font family for any text elements in the ad
5. Make the prompt detailed enough for an AI image generator to create a high-quality advertisement
6. Focus on composition, lighting, and visual hierarchy
7. Ensure the final prompt will result in a cohesive brand-consistent advertisement

Return only the enhanced prompt - no explanations or additional text."""
        
        user_message = f"Original prompt: {user_prompt}\n\nPlease enhance this prompt to create a brand-consistent advertisement following the guidelines above."
    
    try:
        client = genai.Client(vertexai=True, project=project_id, location=location)
        
        # Create URL context tool if any website is available for analysis
        config = None
        if analysis_url:
            url_context_tool = Tool(
                url_context=types.UrlContext()
            )
            config = GenerateContentConfig(
                tools=[url_context_tool],
                response_modalities=["TEXT"],
            )
        
        # Create the content with combined prompt (Gemini doesn't support system role)
        combined_prompt = f"{system_prompt}\n\n{user_message}"
        contents = [
            {"role": "user", "parts": [{"text": combined_prompt}]}
        ]
        
        # Generate content with or without URL context tool
        if config:
            response = client.models.generate_content(
                model=gemini_model_name,
                contents=contents,
                config=config
            )
        else:
            response = client.models.generate_content(
                model=gemini_model_name,
                contents=contents
            )
        
        if response.candidates and response.candidates[0].content.parts:
            enhanced_prompt = response.candidates[0].content.parts[0].text.strip()
            return enhanced_prompt
        else:
            raise ValueError("Gemini did not return a valid response")
            
    except Exception as e:
        raise ValueError(f"Failed to generate enhanced prompt with Gemini: {str(e)}")


# --- Video Generation Endpoints ---

@router.post("/video-generation", response_model=vg.VideoGenerationJob)
def create_video_generation_route(request: vg.VideoGenerationRequest):
    """
    Starts a new text-to-video generation job.
    """
    try:
        job = vg.generate_video_veo(request)
        return job
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except VertexAIError as e:
        raise HTTPException(status_code=500, detail=e.details if hasattr(e, 'details') else str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start video generation job: {str(e)}")

@router.get("/video-generation", response_model=list[vg.VideoGenerationJob])
def get_all_video_jobs_route():
    """
    Lists all video generation jobs.
    """
    return vg.get_all_video_jobs()

@router.get("/video-generation/{job_id}", response_model=vg.VideoGenerationJobResponse)
def get_video_job_route(job_id: str):
    """
    Gets the status of a specific video generation job.
    If the job is still processing, it will check for an update from the backend operation.
    """
    job = vg.check_and_update_job_status(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Video generation job not found")
    
    response_job = vg.VideoGenerationJobResponse(**job.model_dump())

    if response_job.status == "completed" and response_job.output_uri:
        try:
            bucket_name = response_job.output_uri.split('/')[2]
            blob_name = '/'.join(response_job.output_uri.split('/')[3:])
            response_job.signed_url = generate_signed_url(bucket_name, blob_name)
        except (SignedUrlError, IndexError) as e:
            print(f"Failed to generate signed URL for {response_job.output_uri}: {e}")
            # Continue without a signed URL if generation fails
    
    return response_job