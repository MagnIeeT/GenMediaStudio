from pydantic import BaseModel, Field
from typing import Dict, Optional
import uuid
from .audio_generation import generate_audio_tts
from .lyria_api import generate_audio_lyria
from .gcs_utils import generate_signed_url, upload_base64_to_gcs
from google.cloud import firestore
import os
from . import db as firestore_db

class AudioGenerationRequest(BaseModel):
    prompt: str
    style: str = "formal"

class AudioGenerationJobResponse(BaseModel):
    id: str
    state: str
    gcs_uri: Optional[str] = None
    signed_url: Optional[str] = None

def _get_audio_jobs_collection(db: firestore.Client, team_id: str):
    return db.collection("teams").document(team_id).collection("audio_generation_jobs")

def create_audio_generation_job(
    team_id: str,
    request: AudioGenerationRequest,
    bucket_name: str,
    db: firestore.Client,
    is_music: bool = False,
) -> AudioGenerationJobResponse:
    """
    Creates, runs, and stores an audio generation job in Firestore.
    This is a synchronous, blocking function.
    """
    job_id = str(uuid.uuid4())
    audio_jobs_collection = _get_audio_jobs_collection(db, team_id)

    # Create the initial job record
    job_data = {
        "id": job_id,
        "state": "RUNNING",
        "prompt": request.prompt,
        "is_music": is_music,
        "created_at": firestore.SERVER_TIMESTAMP,
    }
    audio_jobs_collection.document(job_id).set(job_data)

    try:
        # Perform the audio generation
        if is_music:
            filename, gcs_uri = generate_audio_lyria(prompt=request.prompt)
            gcs_path = f"generated-music/{filename}"
        else:
            filename, gcs_uri = generate_audio_tts(
                text_to_speak=request.prompt, style=request.style, bucket_name=bucket_name
            )
            gcs_path = f"generated-audio/{filename}"

        signed_url = generate_signed_url(bucket_name, gcs_path)
        
        # Update the job record with the final status
        update_data = {
            "state": "SUCCEEDED",
            "gcs_uri": gcs_uri,
            "signed_url": signed_url,
            "updated_at": firestore.SERVER_TIMESTAMP,
        }
        audio_jobs_collection.document(job_id).set(update_data, merge=True)

    except Exception as e:
        print(f"Audio generation job {job_id} failed: {e}")
        # Update the job record with the failed status
        audio_jobs_collection.document(job_id).set(
            {"state": "FAILED", "updated_at": firestore.SERVER_TIMESTAMP}, merge=True
        )

    # Return the final job status
    job_doc = audio_jobs_collection.document(job_id).get()
    return AudioGenerationJobResponse(**job_doc.to_dict())


def get_audio_job(
    team_id: str, job_id: str, db: firestore.Client
) -> Optional[AudioGenerationJobResponse]:
    """Gets the status of an audio generation job from Firestore."""
    audio_jobs_collection = _get_audio_jobs_collection(db, team_id)
    job_doc = audio_jobs_collection.document(job_id).get()
    if not job_doc.exists:
        return None
    return AudioGenerationJobResponse(**job_doc.to_dict())
