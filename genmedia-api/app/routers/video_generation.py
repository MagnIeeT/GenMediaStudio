from fastapi import APIRouter, HTTPException
from typing import Optional
from .. import video_generation as vg
from ..utils import VertexAIError

router = APIRouter()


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
