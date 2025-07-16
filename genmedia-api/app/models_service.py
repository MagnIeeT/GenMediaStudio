import uuid
from datetime import datetime
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from google.cloud import firestore
from google.api_core.exceptions import Conflict
from fastapi import Depends
from . import db

# --- Pydantic Models ---


class Image(BaseModel):
    gcs_uri: str
    signed_url: Optional[HttpUrl] = None


class ModelSaveRequest(BaseModel):
    name: str
    prompt: str
    image: Image
    aspect_ratio: str


class Model(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    prompt: str
    image: Image
    aspect_ratio: str
    created_at: Optional[datetime] = None


class ModelResponse(BaseModel):
    id: str
    name: str
    prompt: str
    image: Image
    aspect_ratio: str
    created_at: datetime


class AllModelsResponse(BaseModel):
    models: List[ModelResponse]


class ModelSaveSuccessPayload(BaseModel):
    id: str


class ModelSaveSuccessResponse(BaseModel):
    success: bool
    payload: ModelSaveSuccessPayload


# --- Helper Functions ---


def _get_models_collection(team_id: str, db_client: firestore.Client):
    return db_client.collection("teams").document(team_id).collection("models")


def _get_public_url_for_uri(gcs_uri: str) -> Optional[HttpUrl]:
    """Constructs a public URL for a GCS object."""
    try:
        if not gcs_uri.startswith("gs://"):
            return None
        # Remove 'gs://' and split into bucket and blob_name
        bucket_name, blob_name = gcs_uri[5:].split("/", 1)
        return f"https://storage.googleapis.com/{bucket_name}/{blob_name}"
    except (ValueError, IndexError) as e:
        print(f"Failed to construct public URL from GCS URI '{gcs_uri}': {e}")
        return None


def _create_model_response(model_data: dict) -> ModelResponse:
    image_data = model_data.get("image", {})
    gcs_uri = image_data.get("gcs_uri")
    # Per requirements, returning a public URL instead of a signed URL.
    # The GCS bucket must be publicly accessible for this to work.
    # The attribute is kept as 'signed_url' for consistency.
    public_url = (
        _get_public_url_for_uri(gcs_uri) if gcs_uri else image_data.get("signed_uri")
    )

    return ModelResponse(
        id=model_data["id"],
        name=model_data["name"],
        prompt=model_data["prompt"],
        image=Image(gcs_uri=gcs_uri, signed_url=public_url),
        aspect_ratio=model_data["aspect_ratio"],
        created_at=model_data["created_at"],
    )


# --- Service Functions ---


def save_model(
    team_id: str,
    save_request: ModelSaveRequest,
    db_client: firestore.Client = Depends(db.get_db),
) -> Model:
    models_collection = _get_models_collection(team_id, db_client)
    model = Model(**save_request.model_dump())
    model_ref = models_collection.document(model.id)

    try:
        model_doc = model.model_dump()
        model_doc["created_at"] = firestore.SERVER_TIMESTAMP
        # Ensure the nested image object is stored correctly
        image_doc = model.image.model_dump()
        if image_doc.get("signed_url"):
            image_doc["signed_url"] = str(image_doc["signed_url"])
        model_doc["image"] = image_doc
        model_ref.create(model_doc)
    except Conflict:
        raise ValueError(f"Model with id {model.id} already exists.")

    created_doc = model_ref.get()
    if not created_doc.exists:
        raise ValueError(f"Could not retrieve model with id {model.id} after creation.")

    return Model(**created_doc.to_dict())


def get_all_saved_models(
    team_id: str, db_client: firestore.Client = Depends(db.get_db)
) -> AllModelsResponse:
    models_collection = _get_models_collection(team_id, db_client)
    models = []
    for doc in models_collection.order_by(
        "created_at", direction=firestore.Query.DESCENDING
    ).stream():
        models.append(_create_model_response(doc.to_dict()))
    return AllModelsResponse(models=models)
