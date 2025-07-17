import uuid
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional
from google.cloud import firestore
from google.api_core.exceptions import Conflict
from fastapi import Depends
from . import db
from pydantic import HttpUrl
import json
from .prompts import DEFAULT_BRAND_EXTRACT_PROMPT


class BrandKitColors(BaseModel):
    primary_color: str
    secondary_color: str
    accent_color: str


class LogoSet(BaseModel):
    primary_logo: str
    secondary_logo: Optional[str] = None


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


class BrandKitUpdate(BaseModel):
    name: Optional[str] = None
    colors: Optional[BrandKitColors] = None
    logo_set: Optional[LogoSet] = None
    font_family: Optional[str] = None
    web_source: Optional[str] = None


class BrandKitSuccessPayload(BaseModel):
    id: str


class BrandKitSuccessResponse(BaseModel):
    success: bool
    payload: BrandKitSuccessPayload


# --- New Models for URL Extraction ---
class BrandKitExtractRequest(BaseModel):
    url: HttpUrl = Field(
        ..., description="The website URL to analyze for brand insights."
    )
    gemini_model: str = Field(
        "gemini-2.5-flash", description="Gemini model to use for brand extraction."
    )
    gemini_prompt: str = Field(
        default=DEFAULT_BRAND_EXTRACT_PROMPT,
        description="Instructional prompt for Gemini to extract brand info. Must request a specific JSON structure.",
    )


class ExtractedBrandInfo(BaseModel):
    colors: BrandKitColors
    font_family: Optional[str] = Field(
        None, description="The primary font family identified from the website."
    )


def create_brand_kit(
    team_id: str,
    brand_kit_create: BrandKitCreate,
    db: firestore.Client = Depends(db.get_db),
) -> BrandKit:
    brand_kits_collection = (
        db.collection("teams").document(team_id).collection("brand_kits")
    )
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

    created_kit = get_brand_kit(team_id, brand_kit.id, db)
    if created_kit is None:
        raise ValueError(
            f"Could not retrieve brand kit with id {brand_kit.id} after creation."
        )
    return created_kit


def get_brand_kit(
    team_id: str,
    brand_kit_id: str,
    db: firestore.Client = Depends(db.get_db),
) -> Optional[BrandKit]:
    brand_kit_doc = (
        db.collection("teams")
        .document(team_id)
        .collection("brand_kits")
        .document(brand_kit_id)
        .get()
    )
    if brand_kit_doc.exists:
        return BrandKit(**brand_kit_doc.to_dict())
    return None


def get_all_brand_kits(
    team_id: str,
    db: firestore.Client = Depends(db.get_db),
    page: int = 1,
    page_size: int = 10,
) -> list[BrandKit]:
    brand_kits_collection = (
        db.collection("teams").document(team_id).collection("brand_kits")
    )
    query = brand_kits_collection.limit(page_size).offset((page - 1) * page_size)
    return [BrandKit(**doc.to_dict()) for doc in query.stream()]


@firestore.transactional
def update_brand_kit_transaction(
    transaction, brand_kit_ref, brand_kit_update: BrandKitUpdate
):
    snapshot = brand_kit_ref.get(transaction=transaction)
    if not snapshot.exists:
        return None

    update_data = brand_kit_update.model_dump(exclude_unset=True)
    if not update_data:
        return True  # No changes to apply

    update_data["last_updated_at"] = firestore.SERVER_TIMESTAMP
    transaction.update(brand_kit_ref, update_data)
    return True


def update_brand_kit(
    team_id: str,
    brand_kit_id: str,
    brand_kit_update: BrandKitUpdate,
    db_client: firestore.Client = Depends(db.get_db),
) -> Optional[BrandKit]:
    brand_kit_ref = (
        db_client.collection("teams")
        .document(team_id)
        .collection("brand_kits")
        .document(brand_kit_id)
    )
    transaction = db_client.transaction()
    was_updated = update_brand_kit_transaction(
        transaction, brand_kit_ref, brand_kit_update
    )

    if was_updated:
        return get_brand_kit(team_id, brand_kit_id, db_client)

    return None


def delete_brand_kit(
    team_id: str,
    brand_kit_id: str,
    db: firestore.Client = Depends(db.get_db),
) -> bool:
    brand_kit_ref = (
        db.collection("teams")
        .document(team_id)
        .collection("brand_kits")
        .document(brand_kit_id)
    )
    if brand_kit_ref.get().exists:
        brand_kit_ref.delete()
        return True
    return False


async def extract_brand_info_from_url(
    url: str, gemini_model_name: str, project_id: str, location: str, system_prompt: str
) -> ExtractedBrandInfo:
    """
    Uses Gemini with a URL context tool to extract brand information from a website.
    """
    from google import genai
    from google.genai.types import Tool, GenerateContentConfig, Part

    try:
        client = genai.Client(vertexai=True, project=project_id, location=location)

        url_context_tool = Tool(url_context=genai.types.UrlContext())
        config = GenerateContentConfig(
            tools=[url_context_tool],
            response_modalities=["TEXT"],
            response_mime_type="application/json",  # Request JSON output
        )

        # The user message will contain the URL for the tool to process
        user_message = f"Please analyze the website at {url}"

        contents = [
            Part.from_text(text=system_prompt),
            Part.from_text(text=user_message),
        ]

        response = client.models.generate_content(
            model=gemini_model_name, contents=contents, config=config
        )

        if response.candidates and response.candidates[0].content.parts:
            # Combine text from all parts of the response to handle multi-part outputs
            full_response_text = "".join(
                part.text for part in response.candidates[0].content.parts
            )
            response_text = full_response_text.strip()

            if not response_text:
                raise ValueError("Gemini returned an empty response.")
            try:
                # Find the start and end of the JSON object, stripping markdown
                if "```json" in response_text:
                    response_text = response_text.split("```json")[1].split("```")[0]

                json_start = response_text.find("{")
                json_end = response_text.rfind("}") + 1

                if json_start != -1 and json_end != 0:
                    json_str = response_text[json_start:json_end]
                    extracted_data = json.loads(json_str)
                    return ExtractedBrandInfo(**extracted_data)
                else:
                    raise ValueError("No JSON object found in the response.")
            except json.JSONDecodeError:
                raise ValueError(
                    f"Gemini returned a non-JSON response: {response_text}"
                )
        else:
            raise ValueError("Gemini did not return a valid response.")

    except Exception as e:
        raise ValueError(f"Failed to extract brand info with Gemini: {str(e)}")
