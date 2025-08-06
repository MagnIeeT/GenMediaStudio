import uuid
from datetime import datetime
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, Dict, Any, List
from google.cloud import firestore
from google.api_core.exceptions import Conflict
from .gcs_utils import generate_public_url
from .utils import SignedUrlError

from . import db
from fastapi import Depends

# --- Pydantic Models ---


class VtonSaveRequest(BaseModel):
    name: str
    generated_image_uri: str = Field(
        ..., description="GCS URI of the generated VTON image."
    )
    person_image_uri: str = Field(..., description="GCS URI of the person image used.")
    product_image_uri: str = Field(
        ..., description="GCS URI of the product image used."
    )
    original_generation_params: Optional[Dict[str, Any]] = Field(
        None, description="Parameters used for the original generation."
    )


class VtonJob(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    generated_image_uri: str
    person_image_uri: str
    product_image_uri: str
    original_generation_params: Optional[Dict[str, Any]] = None
    created_at: Optional[datetime] = None


class VtonSaveSuccessPayload(BaseModel):
    id: str


class VtonSaveSuccessResponse(BaseModel):
    success: bool
    payload: VtonSaveSuccessPayload


class ImageWithSignedUrl(BaseModel):
    gcs_uri: str
    signed_url: HttpUrl


class VtonJobResponse(BaseModel):
    id: str
    name: str
    generated_image: ImageWithSignedUrl
    person_image: ImageWithSignedUrl
    product_image: ImageWithSignedUrl
    original_generation_params: Optional[Dict[str, Any]] = None
    created_at: datetime


class AllVtonsResponse(BaseModel):
    vtons: List[VtonJobResponse]


# --- Helper Functions ---


def _get_vtons_collection(team_id: str, db_client: firestore.Client):
    return db_client.collection("teams").document(team_id).collection("virtual_try_ons")


def _get_public_url_for_uri(gcs_uri: str) -> HttpUrl:
    try:
        bucket_name = gcs_uri.split("/")[2]
        blob_name = "/".join(gcs_uri.split("/")[3:])
        return generate_public_url(bucket_name, blob_name)
    except (SignedUrlError, IndexError) as e:
        print(f"Failed to generate signed URL for {gcs_uri}: {e}")
        return HttpUrl("https://storage.googleapis.com/placeholder.png")


def _create_vton_job_response(job_data: dict) -> VtonJobResponse:
    return VtonJobResponse(
        id=job_data["id"],
        name=job_data["name"],
        generated_image=ImageWithSignedUrl(
            gcs_uri=job_data["generated_image_uri"],
            signed_url=_get_public_url_for_uri(job_data["generated_image_uri"]),
        ),
        person_image=ImageWithSignedUrl(
            gcs_uri=job_data["person_image_uri"],
            signed_url=_get_public_url_for_uri(job_data["person_image_uri"]),
        ),
        product_image=ImageWithSignedUrl(
            gcs_uri=job_data["product_image_uri"],
            signed_url=_get_public_url_for_uri(job_data["product_image_uri"]),
        ),
        original_generation_params=job_data.get("original_generation_params"),
        created_at=job_data["created_at"],
    )


# --- Service Functions ---


def save_vton_result(
    team_id: str,
    save_request: VtonSaveRequest,
    db_client: firestore.Client = Depends(db.get_db),
) -> VtonJob:
    vtons_collection = _get_vtons_collection(team_id, db_client)
    job = VtonJob(**save_request.model_dump())
    job_ref = vtons_collection.document(job.id)

    try:
        job_doc = job.model_dump()
        job_doc["created_at"] = firestore.SERVER_TIMESTAMP
        job_ref.create(job_doc)
    except Conflict:
        raise ValueError(f"VTON result with id {job.id} already exists.")

    created_doc = job_ref.get()
    if not created_doc.exists:
        raise ValueError(
            f"Could not retrieve VTON result with id {job.id} after creation."
        )

    return VtonJob(**created_doc.to_dict())


def get_saved_vton(
    team_id: str, vton_id: str, db_client: firestore.Client = Depends(db.get_db)
) -> Optional[VtonJobResponse]:
    vtons_collection = _get_vtons_collection(team_id, db_client)
    job_doc = vtons_collection.document(vton_id).get()
    if not job_doc.exists:
        return None

    return _create_vton_job_response(job_doc.to_dict())


def get_all_saved_vtons(
    team_id: str, db_client: firestore.Client = Depends(db.get_db)
) -> AllVtonsResponse:
    vtons_collection = _get_vtons_collection(team_id, db_client)
    vton_jobs = []
    for doc in vtons_collection.order_by(
        "created_at", direction=firestore.Query.DESCENDING
    ).stream():
        vton_jobs.append(_create_vton_job_response(doc.to_dict()))
    return AllVtonsResponse(vtons=vton_jobs)
