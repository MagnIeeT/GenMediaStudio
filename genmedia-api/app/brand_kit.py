import os
from pydantic import BaseModel, HttpUrl
from typing import Dict, Optional
from google.cloud import firestore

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

    def to_firestore(self) -> dict:
        data = self.dict()
        data['font_family'] = str(self.font_family)
        if self.web_source:
            data['web_source'] = str(self.web_source)
        
        logo_set_data = data.get('logo_set', {})
        for key, value in logo_set_data.items():
            logo_set_data[key] = str(value)
            
        return data

# Firestore collection
brand_kits_collection = db.collection('brand_kits')

def create_brand_kit(brand_kit: BrandKit) -> BrandKit:
    brand_kit_ref = brand_kits_collection.document(brand_kit.id)
    if brand_kit_ref.get().exists:
        raise ValueError(f"Brand kit with id {brand_kit.id} already exists")
    brand_kit_ref.set(brand_kit.to_firestore())
    return brand_kit

def get_brand_kit(brand_kit_id: str) -> Optional[BrandKit]:
    brand_kit_doc = brand_kits_collection.document(brand_kit_id).get()
    if brand_kit_doc.exists:
        return BrandKit(**brand_kit_doc.to_dict())
    return None

def get_all_brand_kits() -> list[BrandKit]:
    return [BrandKit(**doc.to_dict()) for doc in brand_kits_collection.stream()]

def update_brand_kit(brand_kit_id: str, brand_kit_update: BrandKit) -> Optional[BrandKit]:
    brand_kit_ref = brand_kits_collection.document(brand_kit_id)
    if not brand_kit_ref.get().exists:
        return None
    brand_kit_ref.set(brand_kit_update.to_firestore())
    return brand_kit_update

def delete_brand_kit(brand_kit_id: str) -> bool:
    brand_kit_ref = brand_kits_collection.document(brand_kit_id)
    if brand_kit_ref.get().exists:
        brand_kit_ref.delete()
        return True
    return False
