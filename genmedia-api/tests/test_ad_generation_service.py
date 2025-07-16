import pytest
from unittest.mock import patch, MagicMock
from app.ad_generation_service import generate_ad_prompt_with_brand_guidelines
from app.brand_kit import BrandKit, BrandKitColors, LogoSet


@pytest.fixture
def mock_genai_client():
    with patch("app.ad_generation_service.genai.Client") as mock_client:
        yield mock_client


def test_generate_ad_prompt_with_brand_guidelines_with_url(mock_genai_client):
    # Arrange
    mock_client_instance = mock_genai_client.return_value
    mock_response = MagicMock()
    mock_response.candidates = [
        MagicMock(content=MagicMock(parts=[MagicMock(text="enhanced prompt")]))
    ]
    mock_client_instance.models.generate_content.return_value = mock_response

    brand_kit = BrandKit(
        id="123",
        name="Test Brand",
        colors=BrandKitColors(
            primary_color="#FF0000",
            secondary_color="#00FF00",
            accent_color="#0000FF",
        ),
        logo_set=LogoSet(primary_logo="https://example.com/logo.png"),
        font_family="Arial",
        web_source="https://example.com",
    )

    # Act
    enhanced_prompt = generate_ad_prompt_with_brand_guidelines(
        user_prompt="test prompt",
        brand_kit=brand_kit,
        project_id="test-project",
        location="test-location",
    )

    # Assert
    assert enhanced_prompt == "enhanced prompt"
    mock_genai_client.assert_called_once()
    mock_client_instance.models.generate_content.assert_called_once()


def test_generate_ad_prompt_with_brand_guidelines_without_url(mock_genai_client):
    # Arrange
    mock_client_instance = mock_genai_client.return_value
    mock_response = MagicMock()
    mock_response.candidates = [
        MagicMock(content=MagicMock(parts=[MagicMock(text="enhanced prompt")]))
    ]
    mock_client_instance.models.generate_content.return_value = mock_response

    # Act
    enhanced_prompt = generate_ad_prompt_with_brand_guidelines(
        user_prompt="test prompt",
        brand_kit=None,
        project_id="test-project",
        location="test-location",
        prompt_template_without_url="{brand_guidelines}",
    )

    # Assert
    assert enhanced_prompt == "enhanced prompt"
    mock_genai_client.assert_called_once()
    mock_client_instance.models.generate_content.assert_called_once()
