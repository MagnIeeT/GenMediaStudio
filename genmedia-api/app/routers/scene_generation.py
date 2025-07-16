from fastapi import APIRouter, HTTPException
from .. import scene_generation_service as sgs
import os

router = APIRouter()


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
