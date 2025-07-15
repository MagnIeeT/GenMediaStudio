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


class PaginatedVideoJobsResponse(BaseModel):
    jobs: list[VideoGenerationJobResponse]
    next_page_token: Optional[str] = None


def _get_video_jobs_collection(team_id: str):
    return db.collection("teams").document(team_id).collection("video_generation_jobs")


def get_video_job(team_id: str, job_id: str) -> Optional[VideoGenerationJobResponse]:
    video_jobs_collection = _get_video_jobs_collection(team_id)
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


def get_all_video_jobs(
    team_id: str, page_size: int = 10, page_token: Optional[str] = None
) -> PaginatedVideoJobsResponse:
    video_jobs_collection = _get_video_jobs_collection(team_id)
    query = video_jobs_collection.order_by(
        "created_at", direction=firestore.Query.DESCENDING
    )

    if page_token:
        last_doc_snapshot = video_jobs_collection.document(page_token).get()
        if last_doc_snapshot.exists:
            query = query.start_after(last_doc_snapshot)

    docs = list(query.limit(page_size + 1).stream())

    next_page_token = None
    if len(docs) > page_size:
        next_page_token = docs[page_size - 1].id
        docs_to_process = docs[:page_size]
    else:
        docs_to_process = docs

    jobs = [VideoGenerationJob(**doc.to_dict()) for doc in docs_to_process]

    updated_jobs = []
    for job in jobs:
        if job.status == "processing":
            updated_job = check_and_update_job_status(team_id, job.id)
            if updated_job:
                updated_jobs.append(updated_job)
        else:
            job_with_url = get_video_job(team_id, job.id)
            if job_with_url:
                updated_jobs.append(job_with_url)

    return PaginatedVideoJobsResponse(
        jobs=updated_jobs, next_page_token=next_page_token
    )


def update_video_job(team_id: str, job_id: str, update_data: dict):
    video_jobs_collection = _get_video_jobs_collection(team_id)
    job_ref = video_jobs_collection.document(job_id)
    job_ref.update(update_data)


def generate_video_veo(
    team_id: str, request: VideoGenerationRequest
) -> VideoGenerationJob:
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
    video_jobs_collection = _get_video_jobs_collection(team_id)
    job_ref = video_jobs_collection.document(job.id)

    try:
        job_doc = job.model_dump()
        job_doc["created_at"] = firestore.SERVER_TIMESTAMP
        job_doc["updated_at"] = firestore.SERVER_TIMESTAMP
        job_ref.create(job_doc)
    except Conflict:
        raise ValueError(f"Video generation job with id {job.id} already exists")

    created_job = get_video_job(team_id, job.id)
    if created_job is None:
        raise ValueError(
            f"Could not retrieve video job with id {job.id} after creation."
        )

    return created_job


def check_and_update_job_status(
    team_id: str, job_id: str
) -> Optional[VideoGenerationJob]:
    """Checks the status of a video generation job and updates Firestore."""
    job = get_video_job(team_id, job_id)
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

        update_video_job(team_id, job_id, update_data)
        return get_video_job(team_id, job_id)

    return job







# {
#     "endpoint": "projects/alchemy-463304/locations/us-central1/publishers/google/models/veo-3.0-generate-preview",
#     "instances": [
#         {
#             "prompt": "ENTER PROMPT HERE",
#             "image": {
#                 "bytesBase64Encoded": "/9j/4AAQSkZJRgABAgEASABIAAD/4",
#                 "mimeType": "image/jpeg",
#             },
#         }

#         "generateAudio": true,
#     }
# }
# EOF

# MODEL_ID="veo-3.0-generate-preview"
# MODEL_ID="veo-2.0-generate-exp"
