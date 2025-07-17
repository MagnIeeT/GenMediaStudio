from fastapi import APIRouter, HTTPException, Depends
from typing import List
from .. import ad_video_generation_service as ad_vgs
from .. import db as firestore_db
from google.cloud import firestore

router = APIRouter()


@router.post(
    "/ad-video-generation/team/{team_id}",
    response_model=ad_vgs.AdVideoGenerationResponse,
)
async def ad_video_generation_route(
    team_id: str,
    request: ad_vgs.AdVideoGenerationRequest,
    db: firestore.Client = Depends(firestore_db.get_db),
):
    """
    Starts a new ad video generation job for a team.
    """
    try:
        response = await ad_vgs.generate_ad_video_from_scenes(team_id, request, db)
        return response
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to start ad video generation job: {str(e)}"
        )


@router.get(
    "/ad-video-generation/status/team/{team_id}/scene/{scene_id}",
    response_model=ad_vgs.AdVideoStatusResponse,
)
def get_ad_video_status_route(
    team_id: str,
    scene_id: str,
    db: firestore.Client = Depends(firestore_db.get_db),
):
    """
    Gets the status of an ad video generation job.
    """
    try:
        status = ad_vgs.get_ad_video_status(team_id, scene_id, db)
        return status
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to get ad video status: {str(e)}"
        )


@router.get(
    "/ad-video-generation/status/team/{team_id}/ad/{ad_id}",
    response_model=List[ad_vgs.AdVideoStatusResponse],
)
def get_full_ad_status_route(
    team_id: str,
    ad_id: str,
    db: firestore.Client = Depends(firestore_db.get_db),
):
    """
    Gets the status of all scenes for a given ad.
    """
    try:
        status = ad_vgs.get_full_ad_status(team_id, ad_id, db)
        return status
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to get ad status: {str(e)}"
        )
