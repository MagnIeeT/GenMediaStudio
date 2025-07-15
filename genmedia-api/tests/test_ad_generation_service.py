import pytest
from unittest.mock import patch, MagicMock
from app.ad_generation_service import generate_ad_prompt_with_brand_guidelines
from app.brand_kit import BrandKit, BrandKitColors, LogoSet


@pytest.mark.asyncio
async def test_generate_ad_prompt_with_brand_guidelines_with_brand_kit_and_url():
    with patch("google.genai.Client") as mock_client:
        mock_generate_content = MagicMock()
        mock_generate_content.candidates = [MagicMock()]
        mock_generate_content.candidates[0].content.parts = [MagicMock()]
        mock_generate_content.candidates[0].content.parts[0].text = "enhanced prompt"
        mock_client.return_value.models.generate_content.return_value = (
            mock_generate_content
        )

        brand_kit = BrandKit(
            id="123",
            name="Test Brand",
            colors=BrandKitColors(
                primary_color="#FF0000",
                secondary_color="#00FF00",
                accent_color="#0000FF",
            ),
            logo_set=LogoSet(
                horizontal_dark="https://example.com/logo_horizontal_dark.png",
                horizontal_light="https://example.com/logo_horizontal_light.png",
                vertical_dark="https://example.com/logo_vertical_dark.png",
                vertical_light="https://example.com/logo_vertical_light.png",
                square_dark="https://example.com/logo_square_dark.png",
                square_light="https://example.com/logo_square_light.png",
            ),
            font_family="Arial",
            web_source="https://example.com",
        )
        enhanced_prompt = generate_ad_prompt_with_brand_guidelines(
            user_prompt="a cat",
            brand_kit=brand_kit,
            url="https://example.com",
        )
        assert enhanced_prompt == "enhanced prompt"
