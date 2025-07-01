import os
from pydantic import BaseModel, HttpUrl
from typing import Optional
from google.cloud import firestore
from google.api_core.exceptions import Conflict

db = firestore.Client(project=os.environ.get("GCP_PROJECT_ID"))

class BrandKitColors(BaseModel):
    primary_color: str
    secondary_color: str
    accent_color: str

class LogoSet(BaseModel):
    horizontal_dark: HttpUrl
    horizontal_light: HttpUrl
    vertical_dark: HttpUrl
    vertical_light: HttpUrl
    square_dark: HttpUrl
    square_light: HttpUrl

class BrandKit(BaseModel):
    id: str
    name: str
    colors: BrandKitColors
    logo_set: LogoSet
    font_family: HttpUrl
    web_source: Optional[HttpUrl] = None

# Firestore collection
brand_kits_collection = db.collection('brand_kits')

def create_brand_kit(brand_kit: BrandKit) -> BrandKit:
    brand_kit_ref = brand_kits_collection.document(brand_kit.id)
    try:
        brand_kit_ref.create(brand_kit.dict())
    except Conflict:
        raise ValueError(f"Brand kit with id {brand_kit.id} already exists")
    return brand_kit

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
    transaction.set(brand_kit_ref, brand_kit_update.dict())
    return brand_kit_update

def update_brand_kit(brand_kit_id: str, brand_kit_update: BrandKit) -> Optional[BrandKit]:
    brand_kit_ref = brand_kits_collection.document(brand_kit_id)
    transaction = db.transaction()
    return update_brand_kit_transaction(transaction, brand_kit_ref, brand_kit_update)

def delete_brand_kit(brand_kit_id: str) -> bool:
    brand_kit_ref = brand_kits_collection.document(brand_kit_id)
    if brand_kit_ref.get().exists:
        brand_kit_ref.delete()
        return True
    return False
