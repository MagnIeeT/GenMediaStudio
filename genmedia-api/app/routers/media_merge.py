from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from google.cloud import firestore
from pydantic import BaseModel, Field

from .. import db
from .. import media_merge_service as mms

router = APIRouter()


class MediaMergeRequest(BaseModel):
    video_gcs_uri: str = Field(..., description="GCS URI of the video file.")
    audio_gcs_uri: Optional[str] = Field(
        None, description="Optional GCS URI of the audio file (e.g., narration)."
    )
    music_gcs_uri: Optional[str] = Field(
        None, description="Optional GCS URI of the music file."
    )


@router.post("/media-merge/team/{team_id}", response_model=mms.MediaMergeJob)
def merge_media_route(
    team_id: str,
    request: MediaMergeRequest,
    db_client: firestore.Client = Depends(db.get_db),
):
    """
    Merges a video with audio and music tracks.
    """
    try:
        result = mms.merge_media(
            team_id=team_id,
            video_gcs_uri=request.video_gcs_uri,
            audio_gcs_uri=request.audio_gcs_uri,
            music_gcs_uri=request.music_gcs_uri,
            db_client=db_client,
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # It's good practice to log the exception here
        print(f"Unexpected error in /media-merge: {type(e).__name__} - {str(e)}")
        raise HTTPException(
            status_code=500, detail=f"An unexpected error occurred: {str(e)}"
        )


@router.get("/media-merge/team/{team_id}", response_model=List[mms.MediaMergeJob])
def list_merged_videos_route(
    team_id: str,
    db_client: firestore.Client = Depends(db.get_db),
):
    """
    Lists all merged video jobs for a team.
    """
    try:
        return mms.get_all_merged_videos(team_id, db_client)
    except Exception as e:
        print(f"Unexpected error in list_merged_videos: {type(e).__name__} - {str(e)}")
        raise HTTPException(
            status_code=500, detail=f"An unexpected error occurred: {str(e)}"
        )


@router.get("/media-merge/{job_id}/team/{team_id}", response_model=mms.MediaMergeJob)
def get_merged_video_route(
    team_id: str,
    job_id: str,
    db_client: firestore.Client = Depends(db.get_db),
):
    """
    Retrieves a specific merged video job by its ID.
    """
    try:
        job = mms.get_merged_video(team_id, job_id, db_client)
        if not job:
            raise HTTPException(status_code=404, detail="Merged video job not found")
        return job
    except Exception as e:
        print(f"Unexpected error in get_merged_video: {type(e).__name__} - {str(e)}")
        raise HTTPException(
            status_code=500, detail=f"An unexpected error occurred: {str(e)}"
        )


class VideoStitchRequest(BaseModel):
    video_gcs_uris: List[str] = Field(
        ..., min_items=2, description="A list of GCS URIs for the videos to stitch."
    )
    transition: Optional[str] = Field(
        "crossfade",
        description="The transition effect to use between clips. Currently only 'crossfade' is supported.",
    )
    transition_duration: Optional[float] = Field(
        1.0, description="The duration of the transition in seconds."
    )


@router.post("/media-merge/stitch/team/{team_id}", response_model=mms.VideoStitchJob)
def stitch_videos_route(
    team_id: str,
    request: VideoStitchRequest,
    db_client: firestore.Client = Depends(db.get_db),
):
    """
    Stitches multiple videos together with an optional transition.
    """
    try:
        result = mms.stitch_videos(
            team_id=team_id,
            video_gcs_uris=request.video_gcs_uris,
            transition=request.transition,
            transition_duration=request.transition_duration,
            db_client=db_client,
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"Unexpected error in /media-merge/stitch: {type(e).__name__} - {str(e)}")
        raise HTTPException(
            status_code=500, detail=f"An unexpected error occurred: {str(e)}"
        )
