from typing import Optional
from . import brand_kit as bk
from .prompts import (
    AD_GENERATION_SYSTEM_PROMPT_WITH_BRAND_KIT_AND_URL,
    AD_GENERATION_SYSTEM_PROMPT_WITH_URL_ONLY,
    AD_GENERATION_SYSTEM_PROMPT_WITH_BRAND_KIT_ONLY,
)
from google import genai
from google.genai.types import Tool, GenerateContentConfig
from google.genai import types


def generate_ad_prompt_with_brand_guidelines(
    user_prompt: str,
    brand_kit: Optional[bk.BrandKit] = None,
    url: Optional[str] = None,
    gemini_model_name: str = "gemini-2.0-flash-exp",
    project_id: str = "",
    location: str = "",
) -> str:
    """
    Use Gemini to enhance a user prompt with brand kit guidelines and/or website analysis for ad generation.
    Uses URL context tool to analyze websites for brand insights.
    """
    # Determine the URL to analyze (brand kit website or provided URL)
    analysis_url = None
    if brand_kit and brand_kit.web_source:
        analysis_url = brand_kit.web_source
    elif url:
        analysis_url = url

    # Create brand guidelines if brand kit is provided
    brand_guidelines = ""
    if brand_kit:
        brand_guidelines = f"""
Brand Guidelines for {brand_kit.name}:
- Primary Color: {brand_kit.colors.primary_color}
- Secondary Color: {brand_kit.colors.secondary_color}
- Accent Color: {brand_kit.colors.accent_color}
- Font Family: {brand_kit.font_family}
- Logo Set Available: Horizontal (dark/light), Vertical (dark/light), Square (dark/light)
"""
        if brand_kit.web_source:
            brand_guidelines += f"- Brand Website: {brand_kit.web_source}"

    # Create system prompt based on available information
    if analysis_url:
        if brand_kit:
            # Both brand kit and URL available
            system_prompt = AD_GENERATION_SYSTEM_PROMPT_WITH_BRAND_KIT_AND_URL.format(
                brand_guidelines=brand_guidelines, analysis_url=analysis_url
            )
            user_message = f"Original prompt: {user_prompt}\n\nPlease analyze the brand website {analysis_url} and enhance this prompt to create a brand-consistent advertisement following the guidelines above."
        else:
            # Only URL available, no brand kit
            system_prompt = AD_GENERATION_SYSTEM_PROMPT_WITH_URL_ONLY.format(
                analysis_url=analysis_url
            )
            user_message = f"Original prompt: {user_prompt}\n\nPlease analyze the website {analysis_url} and enhance this prompt to create a brand-consistent advertisement following the guidelines above."
    else:
        # Only brand kit available, no website
        system_prompt = AD_GENERATION_SYSTEM_PROMPT_WITH_BRAND_KIT_ONLY.format(
            brand_guidelines=brand_guidelines
        )
        user_message = f"Original prompt: {user_prompt}\n\nPlease enhance this prompt to create a brand-consistent advertisement following the guidelines above."

    try:
        client = genai.Client(vertexai=True, project=project_id, location=location)

        # Create URL context tool if any website is available for analysis
        config = None
        if analysis_url:
            url_context_tool = Tool(url_context=types.UrlContext())
            config = GenerateContentConfig(
                tools=[url_context_tool],
                response_modalities=["TEXT"],
            )

        # Create the content with combined prompt (Gemini doesn't support system role)
        combined_prompt = f"{system_prompt}\n\n{user_message}"
        contents = [{"role": "user", "parts": [{"text": combined_prompt}]}]

        # Generate content with or without URL context tool
        if config:
            response = client.models.generate_content(
                model=gemini_model_name, contents=contents, config=config
            )
        else:
            response = client.models.generate_content(
                model=gemini_model_name, contents=contents
            )

        if response.candidates and response.candidates[0].content.parts:
            enhanced_prompt = response.candidates[0].content.parts[0].text.strip()
            return enhanced_prompt
        else:
            raise ValueError("Gemini did not return a valid response")

    except Exception as e:
        raise ValueError(
            f"Failed to generate enhanced prompt with Gemini: {str(e)}"
        ) from e
