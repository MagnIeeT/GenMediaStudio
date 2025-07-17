from fastapi import APIRouter, HTTPException, Depends
from .. import brand_kit as bk
from .. import db
from google.cloud import firestore
import os

router = APIRouter()


@router.post("/brand-kits/team/{team_id}", response_model=bk.BrandKitSuccessResponse)
def create_brand_kit_route(
    team_id: str,
    brand_kit: bk.BrandKitCreate,
    db_client: firestore.Client = Depends(db.get_db),
):
    try:
        created_kit = bk.create_brand_kit(team_id, brand_kit, db_client)
        return bk.BrandKitSuccessResponse(
            success=True, payload=bk.BrandKitSuccessPayload(id=created_kit.id)
        )
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/brand-kits/{brand_kit_id}/team/{team_id}", response_model=bk.BrandKit)
def get_brand_kit_route(
    team_id: str,
    brand_kit_id: str,
    db_client: firestore.Client = Depends(db.get_db),
):
    brand_kit = bk.get_brand_kit(team_id, brand_kit_id, db_client)
    if not brand_kit:
        raise HTTPException(status_code=404, detail="Brand kit not found")
    return brand_kit


@router.get("/brand-kits/team/{team_id}", response_model=list[bk.BrandKit])
def get_all_brand_kits_route(
    team_id: str,
    db_client: firestore.Client = Depends(db.get_db),
    page: int = 1,
    page_size: int = 10,
):
    return bk.get_all_brand_kits(team_id, db_client, page, page_size)


@router.put(
    "/brand-kits/{brand_kit_id}/team/{team_id}",
    response_model=bk.BrandKitSuccessResponse,
)
def update_brand_kit_route(
    team_id: str,
    brand_kit_id: str,
    brand_kit_update: bk.BrandKitCreate,
    db_client: firestore.Client = Depends(db.get_db),
):
    # The id is now sourced from the url and the body is a create model
    full_brand_kit = bk.BrandKit(id=brand_kit_id, **brand_kit_update.model_dump())
    updated_kit = bk.update_brand_kit(team_id, brand_kit_id, full_brand_kit, db_client)
    if not updated_kit:
        raise HTTPException(status_code=404, detail="Brand kit not found")
    return bk.BrandKitSuccessResponse(
        success=True, payload=bk.BrandKitSuccessPayload(id=updated_kit.id)
    )


@router.delete("/brand-kits/{brand_kit_id}/team/{team_id}")
def delete_brand_kit_route(
    team_id: str,
    brand_kit_id: str,
    db_client: firestore.Client = Depends(db.get_db),
):
    if not bk.delete_brand_kit(team_id, brand_kit_id, db_client):
        raise HTTPException(status_code=404, detail="Brand kit not found")
    return {"message": "Brand kit deleted successfully"}


@router.post("/brand-kits/extract-from-url", response_model=bk.ExtractedBrandInfo)
async def extract_brand_kit_from_url(request: bk.BrandKitExtractRequest):
    """
    Analyzes a website URL with Gemini AI to extract brand information like
    colors and fonts, which can be used to pre-fill a new brand kit.
    """
    gcp_project_id = os.environ.get("GCP_PROJECT_ID")
    gcp_location = os.environ.get("GCP_LOCATION")

    if not gcp_project_id or not gcp_location:
        raise HTTPException(
            status_code=500,
            detail="GCP_PROJECT_ID or GCP_LOCATION not configured for Gemini.",
        )

    try:
        extracted_info = await bk.extract_brand_info_from_url(
            url=str(request.url),
            gemini_model_name=request.gemini_model,
            project_id=gcp_project_id,
            location=gcp_location,
            system_prompt=request.gemini_prompt,
        )
        return extracted_info
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(
            f"Unexpected error in /brand-kits/extract-from-url: {type(e).__name__} - {str(e)}"
        )
        raise HTTPException(
            status_code=500, detail=f"An unexpected error occurred: {str(e)}"
        )
