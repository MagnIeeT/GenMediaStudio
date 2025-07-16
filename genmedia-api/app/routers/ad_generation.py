from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from .. import brand_kit as bk
from .. import ad_generation_service
from ..prompts import DEFAULT_AD_PROMPT_WITH_URL, DEFAULT_AD_PROMPT_WITHOUT_URL
import os

router = APIRouter()


class AdGenerationPromptRequest(BaseModel):
    prompt: str = Field(..., description="User's initial prompt for the ad.")
    brand_kit_id: Optional[str] = Field(
        None,
        description="ID of the brand kit to use for guidelines and website analysis.",
    )
    gemini_model: str = Field(
        "gemini-2.5-flash", description="Gemini model to use for prompt generation."
    )
    gemini_prompt_with_url: str = Field(
        default=DEFAULT_AD_PROMPT_WITH_URL,
        description="Instructional prompt template for Gemini when a website URL is available for analysis. Must include {brand_guidelines} and {analysis_url} placeholders.",
    )
    gemini_prompt_without_url: str = Field(
        default=DEFAULT_AD_PROMPT_WITHOUT_URL,
        description="Instructional prompt template for Gemini when only brand kit data (no URL) is available. Must include {brand_guidelines} placeholder.",
    )


class AdGenerationPromptResponse(BaseModel):
    brand_kit_id: Optional[str] = Field(None, description="ID of the brand kit used.")
    url_analyzed: Optional[str] = Field(
        None,
        description="Website URL from the brand kit that was analyzed (if available).",
    )
    original_prompt: str = Field(..., description="User's original prompt.")
    enhanced_prompt: str = Field(
        ..., description="Enhanced prompt following brand guidelines."
    )
    brand_kit_name: Optional[str] = Field(
        None, description="Name of the brand kit used."
    )


@router.post("/ad-generation/suggest-prompt", response_model=AdGenerationPromptResponse)
async def suggest_ad_prompt(request: AdGenerationPromptRequest):
    """
    Generate an enhanced ad prompt using brand kit guidelines and website analysis with Gemini AI.
    """
    brand_kit = None
    if request.brand_kit_id:
        brand_kit = bk.get_brand_kit(request.brand_kit_id)
        if not brand_kit:
            raise HTTPException(
                status_code=404,
                detail=f"Brand kit with ID '{request.brand_kit_id}' not found",
            )

    gcp_project_id = os.environ.get("GCP_PROJECT_ID")
    gcp_location = os.environ.get("GCP_LOCATION")

    if not gcp_project_id or not gcp_location:
        raise HTTPException(
            status_code=500,
            detail="GCP_PROJECT_ID or GCP_LOCATION not configured for Gemini.",
        )
    try:
        enhanced_prompt = (
            ad_generation_service.generate_ad_prompt_with_brand_guidelines(
                user_prompt=request.prompt,
                brand_kit=brand_kit,
                gemini_model_name=request.gemini_model,
                project_id=gcp_project_id,
                location=gcp_location,
                prompt_template_with_url=request.gemini_prompt_with_url,
                prompt_template_without_url=request.gemini_prompt_without_url,
            )
        )

        return AdGenerationPromptResponse(
            brand_kit_id=request.brand_kit_id,
            url_analyzed=brand_kit.web_source if brand_kit else None,
            original_prompt=request.prompt,
            enhanced_prompt=enhanced_prompt,
            brand_kit_name=brand_kit.name if brand_kit else None,
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(
            f"Unexpected error in /ad-generation/suggest-prompt: {type(e).__name__} - {str(e)}"
        )
        raise HTTPException(
            status_code=500, detail=f"An unexpected error occurred: {str(e)}"
        )
