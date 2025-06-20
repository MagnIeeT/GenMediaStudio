from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import Response
import os
from pydantic import BaseModel
from .gcs_utils import get_image_from_gcs
from .image_generation import (
    generate_image_imagen, 
    IMAGEN_MODELS, 
    SUPPORTED_ASPECT_RATIOS, 
    SUPPORTED_SAFETY_FILTER_LEVELS,
    SUPPORTED_PERSON_GENERATION,
    SUPPORTED_MIME_TYPES
)
from .utils import VertexAIError
from agent import invoke_agent
from enum import Enum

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

class InteractRequest(BaseModel):
    query: str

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
    """Serves an image from the GCS bucket."""
    bucket_name = os.environ.get("GCS_BUCKET_NAME")
    image_data, mimetype = get_image_from_gcs(bucket_name, filename)
    if image_data:
        return Response(content=image_data.getvalue(), media_type=mimetype)
    raise HTTPException(status_code=404, detail="Image not found")

@router.post("/interact")
def interact_with_agent_route(request: InteractRequest):
    try:
        agent_response = invoke_agent(request.dict())
        return agent_response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process request with ADK agent: {str(e)}")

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
            results.append({
                "image_url": f"/images/{image_filename}",
                "gcs_uri": gcs_uri
            })
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except VertexAIError as e:
        raise HTTPException(status_code=500, detail=e.details)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate image: {str(e)}")

    if results:
        return {"generated_images": results}
    else:
        raise HTTPException(status_code=500, detail="Failed to generate image")