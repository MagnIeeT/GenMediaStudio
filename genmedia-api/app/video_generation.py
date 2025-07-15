import os
import uuid
from datetime import datetime
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional
from google.cloud import firestore
from google.api_core.exceptions import Conflict
from google import genai
from types import SimpleNamespace

from .utils import VertexAIError, SignedUrlError
from .gcs_utils import generate_signed_url

db = firestore.Client(project=os.environ.get("GCP_PROJECT_ID"))


class VideoGenerationRequest(BaseModel):
    prompt: str
    aspect_ratio: str = "16:9"
    number_of_videos: int = 1
    duration_seconds: int = 8
    person_generation: str = "allow_all"
    generate_audio: bool = True


class VideoGenerationJob(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    prompt: str
    operation_id: Optional[str] = None
    output_gcs_bucket: str
    output_uri: Optional[str] = None
    status: str = "pending"
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class VideoGenerationJobResponse(VideoGenerationJob):
    signed_url: Optional[HttpUrl] = None


video_jobs_collection = db.collection("video_generation_jobs")


def get_video_job(job_id: str) -> Optional[VideoGenerationJobResponse]:
    job_doc = video_jobs_collection.document(job_id).get()
    if not job_doc.exists:
        return None

    job_data = job_doc.to_dict()
    job = VideoGenerationJobResponse(**job_data)

    if job.status == "completed" and job.output_uri:
        try:
            bucket_name = job.output_uri.split("/")[2]
            blob_name = "/".join(job.output_uri.split("/")[3:])
            job.signed_url = generate_signed_url(bucket_name, blob_name)
        except (SignedUrlError, IndexError) as e:
            print(f"Failed to generate signed URL for {job.output_uri}: {e}")

    return job


def get_all_video_jobs() -> list[VideoGenerationJob]:
    return [
        VideoGenerationJob(**doc.to_dict()) for doc in video_jobs_collection.stream()
    ]


def update_video_job(job_id: str, update_data: dict):
    job_ref = video_jobs_collection.document(job_id)
    job_ref.update(update_data)


def generate_video_veo(request: VideoGenerationRequest) -> VideoGenerationJob:
    """Generates a video using the Veo model and creates a job record in Firestore."""
    project_id = os.environ.get("GCP_PROJECT_ID")
    bucket_name = os.environ.get("GCS_BUCKET_NAME")
    if not bucket_name:
        raise ValueError("GCS_BUCKET_NAME environment variable not set.")

    output_gcs_uri = f"gs://{bucket_name}/video-generation"

    client = genai.Client(vertexai=True, project=project_id, location="global")

    try:
        operation = client.models.generate_videos(
            model="veo-3.0-generate-preview",
            prompt=request.prompt,
            config=dict(
                aspect_ratio=request.aspect_ratio,
                output_gcs_uri=output_gcs_uri,
                number_of_videos=request.number_of_videos,
                duration_seconds=request.duration_seconds,
                person_generation=request.person_generation,
                generate_audio=request.generate_audio,
            ),
        )
    except Exception as e:
        raise VertexAIError(
            "Vertex AI API Error during video generation", details=str(e)
        )

    job_data = {
        "prompt": request.prompt,
        "operation_id": operation.name,
        "output_gcs_bucket": output_gcs_uri,
        "status": "processing",
    }

    job = VideoGenerationJob(**job_data)
    job_ref = video_jobs_collection.document(job.id)

    try:
        job_doc = job.model_dump()
        job_doc["created_at"] = firestore.SERVER_TIMESTAMP
        job_doc["updated_at"] = firestore.SERVER_TIMESTAMP
        job_ref.create(job_doc)
    except Conflict:
        raise ValueError(f"Video generation job with id {job.id} already exists")

    created_job = get_video_job(job.id)
    if created_job is None:
        raise ValueError(
            f"Could not retrieve video job with id {job.id} after creation."
        )

    return created_job


def check_and_update_job_status(job_id: str) -> Optional[VideoGenerationJob]:
    """Checks the status of a video generation job and updates Firestore."""
    job = get_video_job(job_id)
    if not job or not job.operation_id or job.status != "processing":
        return job

    project_id = os.environ.get("GCP_PROJECT_ID")
    client = genai.Client(vertexai=True, project=project_id, location="global")

    try:
        op_ref = SimpleNamespace(name=job.operation_id)
        operation = client.operations.get(op_ref)
    except Exception as e:
        print(f"Error fetching operation {job.operation_id}: {e}")
        return job

    if operation.done:
        update_data = {"updated_at": firestore.SERVER_TIMESTAMP}
        if operation.response:
            if operation.result and operation.result.generated_videos:
                video_uri = operation.result.generated_videos[0].video.uri
                update_data["status"] = "completed"
                update_data["output_uri"] = video_uri
            else:
                update_data["status"] = "completed_with_no_output"
        else:
            update_data["status"] = "failed"

        update_video_job(job_id, update_data)
        return get_video_job(job_id)

    return job
