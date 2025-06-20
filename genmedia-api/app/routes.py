from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import FileResponse
import os
from pydantic import BaseModel
from .gcs_utils import get_image_from_gcs
from .image_generation import generate_image_imagen, IMAGEN_MODELS
from .utils import VertexAIError
from agent import invoke_agent

router = APIRouter()

class InteractRequest(BaseModel):
    query: str

class GenerateImageRequest(BaseModel):
    prompt: str
    model: str
    number_of_images: int = 1
    aspect_ratio: str = "1:1"
    negative_prompt: str = ""
    person_generation: str = "allow_adult"
    safety_filter_level: str = "block_medium_and_above"
    add_watermark: bool = True
    output_mime_type: str = "image/png"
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
        return FileResponse(image_data, media_type=mimetype)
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
            model=request.model,
            number_of_images=request.number_of_images,
            aspect_ratio=request.aspect_ratio,
            negative_prompt=request.negative_prompt,
            person_generation=request.person_generation,
            safety_filter_level=request.safety_filter_level,
            add_watermark=request.add_watermark,
            output_mime_type=request.output_mime_type,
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