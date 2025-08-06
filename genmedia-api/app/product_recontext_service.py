import uuid
from datetime import datetime
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, Dict, Any, List
from google.cloud import firestore
from google.api_core.exceptions import Conflict
from fastapi import Depends

from .gcs_utils import generate_public_url
from .utils import SignedUrlError

from . import db

# --- Pydantic Models for Firestore Persistence ---


class RecontextSaveRequest(BaseModel):
    name: str
    generated_image_uri: str = Field(
        ..., description="GCS URI of the selected generated image."
    )
    input_product_images_uris: List[str] = Field(
        ..., description="GCS URIs of the original product images used."
    )
    prompt: str
    product_description: Optional[str] = None
    enhance_prompt: bool
    base_steps: int
    sample_count: int
    seed: Optional[int] = None
    safety_setting: str
    person_generation: str
    add_watermark: bool


class RecontextJob(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    generated_image_uri: str
    input_product_images_uris: List[str]
    prompt: str
    product_description: Optional[str] = None
    enhance_prompt: bool
    base_steps: int
    sample_count: int
    seed: Optional[int] = None
    safety_setting: str
    person_generation: str
    add_watermark: bool
    created_at: Optional[datetime] = None


class RecontextSaveSuccessPayload(BaseModel):
    id: str


class RecontextSaveSuccessResponse(BaseModel):
    success: bool
    payload: RecontextSaveSuccessPayload


class ImageWithSignedUrl(BaseModel):
    gcs_uri: str
    signed_url: HttpUrl


class RecontextJobResponse(BaseModel):
    id: str
    name: str
    generated_image: ImageWithSignedUrl
    input_product_images: List[ImageWithSignedUrl]
    prompt: str
    product_description: Optional[str] = None
    enhance_prompt: bool
    base_steps: int
    sample_count: int
    seed: Optional[int] = None
    safety_setting: str
    person_generation: str
    add_watermark: bool
    created_at: datetime


class AllRecontextResponse(BaseModel):
    product_contextualizations: List[RecontextJobResponse]


# --- Helper Functions ---


def _get_recontext_collection(team_id: str, db_client: firestore.Client):
    return (
        db_client.collection("teams")
        .document(team_id)
        .collection("product_recontextualizations")
    )


def _get_public_url_for_uri(gcs_uri: str) -> Optional[HttpUrl]:
    """Helper to get a signed URL from a GCS URI."""
    if not gcs_uri:
        return None
    try:
        bucket_name, blob_name = gcs_uri.replace("gs://", "").split("/", 1)
        return generate_public_url(bucket_name, blob_name)
    except (ValueError, SignedUrlError) as e:
        print(f"Could not generate signed URL for {gcs_uri}: {e}")
        # In case of error, return a placeholder or None
        return HttpUrl("https://storage.googleapis.com/placeholder.png")


def _create_recontext_job_response(job_data: dict) -> RecontextJobResponse:
    """Creates a RecontextJobResponse from Firestore data."""
    input_images = [
        ImageWithSignedUrl(gcs_uri=uri, signed_url=_get_public_url_for_uri(uri))
        for uri in job_data.get("input_product_images_uris", [])
    ]

    # Create a new dictionary for the response, starting with the original data
    response_data = job_data.copy()

    # Replace/add the transformed fields
    response_data["generated_image"] = ImageWithSignedUrl(
        gcs_uri=job_data["generated_image_uri"],
        signed_url=_get_public_url_for_uri(job_data["generated_image_uri"]),
    )
    response_data["input_product_images"] = input_images

    # Remove the old fields that are not in the response model
    response_data.pop("generated_image_uri", None)
    response_data.pop("input_product_images_uris", None)

    return RecontextJobResponse(**response_data)


# --- Service Functions ---


def save_recontext_result(
    team_id: str,
    save_request: RecontextSaveRequest,
    db_client: firestore.Client = Depends(db.get_db),
) -> RecontextJob:
    recontext_collection = _get_recontext_collection(team_id, db_client)
    job = RecontextJob(**save_request.model_dump())
    job_ref = recontext_collection.document(job.id)

    try:
        job_doc = job.model_dump()
        job_doc["created_at"] = firestore.SERVER_TIMESTAMP
        job_ref.create(job_doc)
    except Conflict:
        raise ValueError(
            f"Product recontextualization result with id {job.id} already exists."
        )

    created_doc = job_ref.get()
    if not created_doc.exists:
        raise ValueError(
            f"Could not retrieve product recontextualization result with id {job.id} after creation."
        )

    return RecontextJob(**created_doc.to_dict())


def get_all_saved_recontext_results(
    team_id: str, db_client: firestore.Client = Depends(db.get_db)
) -> AllRecontextResponse:
    recontext_collection = _get_recontext_collection(team_id, db_client)
    recontext_jobs = []
    for doc in recontext_collection.order_by(
        "created_at", direction=firestore.Query.DESCENDING
    ).stream():
        recontext_jobs.append(_create_recontext_job_response(doc.to_dict()))
    return AllRecontextResponse(product_contextualizations=recontext_jobs)
