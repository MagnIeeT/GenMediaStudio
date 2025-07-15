from typing import Optional
from . import brand_kit as bk
from .prompts import (
    DEFAULT_AD_PROMPT_WITH_URL,
    DEFAULT_AD_PROMPT_WITH_URL
)
from google import genai
from google.genai.types import Tool, GenerateContentConfig
from google.genai import types


def generate_ad_prompt_with_brand_guidelines(
    user_prompt: str,
    brand_kit: bk.BrandKit,
    gemini_model_name: str = "gemini-1.5-flash",
    project_id: str = "",
    location: str = "",
    prompt_template_with_url: str = DEFAULT_AD_PROMPT_WITH_URL,
    prompt_template_without_url: str = DEFAULT_AD_PROMPT_WITH_URL
) -> str:
    """
    Starts a new text-to-video generation job.
    """
    from google import genai
    from google.genai.types import Tool, GenerateContentConfig
    from google.genai import types
    
    # The URL to analyze comes directly from the brand kit
    analysis_url = brand_kit.web_source
    
    # Create brand guidelines string focusing only on colors
    brand_guidelines = f"""
Brand Color Theme for {brand_kit.name}:
- Primary Color: {brand_kit.colors.primary_color}
- Secondary Color: {brand_kit.colors.secondary_color}
- Accent Color: {brand_kit.colors.accent_color}
"""
    
    # Create system prompt based on available information
    if analysis_url:
        system_prompt = prompt_template_with_url.format(
            brand_guidelines=brand_guidelines,
            analysis_url=analysis_url
        )
            
        user_message = f"Original prompt: {user_prompt}\n\nPlease analyze the brand website {analysis_url} and enhance this prompt to create a brand-consistent advertisement following the guidelines above."
    else:
        system_prompt = prompt_template_without_url.format(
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



