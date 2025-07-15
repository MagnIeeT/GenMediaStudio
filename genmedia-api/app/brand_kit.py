import os
import uuid
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional
from google.cloud import firestore
from google.api_core.exceptions import Conflict

# Declare db and brand_kits_collection at the module level
db: Optional[firestore.Client] = None
brand_kits_collection: Optional[firestore.CollectionReference] = None


def init_db():
    """Initializes the Firestore client and collection."""
    global db, brand_kits_collection
    project_id = os.environ.get("GCP_PROJECT_ID")
    if not project_id:
        raise ValueError("GCP_PROJECT_ID environment variable is not set.")
    db = firestore.Client(project=project_id)
    brand_kits_collection = db.collection("brand_kits")


class BrandKitColors(BaseModel):
    primary_color: str
    secondary_color: str
    accent_color: str


class LogoSet(BaseModel):
    horizontal_dark: str
    horizontal_light: str
    vertical_dark: str
    vertical_light: str
    square_dark: str
    square_light: str


class BrandKit(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    colors: BrandKitColors
    logo_set: LogoSet
    font_family: str
    web_source: Optional[str] = None
    created_at: Optional[datetime] = None
    last_updated_at: Optional[datetime] = None


class BrandKitCreate(BaseModel):
    name: str
    colors: BrandKitColors
    logo_set: LogoSet
    font_family: str
    web_source: Optional[str] = None


# Firestore collection


def create_brand_kit(brand_kit_create: BrandKitCreate) -> BrandKit:
    brand_kit_data = brand_kit_create.model_dump()
    brand_kit = BrandKit(**brand_kit_data)
    brand_kit_ref = brand_kits_collection.document(brand_kit.id)
    try:
        brand_kit_doc = brand_kit.model_dump()
        brand_kit_doc["created_at"] = firestore.SERVER_TIMESTAMP
        brand_kit_doc["last_updated_at"] = firestore.SERVER_TIMESTAMP
        brand_kit_ref.create(brand_kit_doc)
    except Conflict:
        raise ValueError(f"Brand kit with id {brand_kit.id} already exists")

    created_kit = get_brand_kit(brand_kit.id)
    if created_kit is None:
        raise ValueError(
            f"Could not retrieve brand kit with id {brand_kit.id} after creation."
        )
    return created_kit


def get_brand_kit(brand_kit_id: str) -> Optional[BrandKit]:
    brand_kit_doc = brand_kits_collection.document(brand_kit_id).get()
    if brand_kit_doc.exists:
        return BrandKit(**brand_kit_doc.to_dict())
    return None


def get_all_brand_kits() -> list[BrandKit]:
    return [BrandKit(**doc.to_dict()) for doc in brand_kits_collection.stream()]


@firestore.transactional
def update_brand_kit_transaction(transaction, brand_kit_ref, brand_kit_update):
    snapshot = brand_kit_ref.get(transaction=transaction)
    if not snapshot.exists:
        return None

    update_data = brand_kit_update.model_dump()
    # id and created_at should not be updated by the client
    update_data.pop("id", None)
    update_data.pop("created_at", None)

    update_data["last_updated_at"] = firestore.SERVER_TIMESTAMP
    transaction.update(brand_kit_ref, update_data)
    return True


def update_brand_kit(
    brand_kit_id: str, brand_kit_update: BrandKit
) -> Optional[BrandKit]:
    brand_kit_ref = brand_kits_collection.document(brand_kit_id)
    transaction = db.transaction()
    was_updated = update_brand_kit_transaction(
        transaction, brand_kit_ref, brand_kit_update
    )

    if was_updated:
        return get_brand_kit(brand_kit_id)

    return None


def delete_brand_kit(brand_kit_id: str) -> bool:
    brand_kit_ref = brand_kits_collection.document(brand_kit_id)
    if brand_kit_ref.get().exists:
        brand_kit_ref.delete()
        return True
    return False
