import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app import create_app
from app.routers.product_photoshoot import router

app = create_app()
client = TestClient(router)


@pytest.fixture
def mock_photoshoot_service():
    with patch("app.routers.product_photoshoot.photoshoot_service") as mock_service:
        yield mock_service


@pytest.fixture
def mock_storage_client():
    with patch("app.routers.product_photoshoot.storage.Client") as mock_client:
        yield mock_client


def test_suggest_product_photoshoot_prompt_success(
    mock_photoshoot_service, mock_storage_client
):
    # Arrange
    mock_storage_client.return_value.bucket.return_value.blob.return_value.exists.return_value = True
    mock_storage_client.return_value.bucket.return_value.blob.return_value.download_as_bytes.return_value = b"test_image_bytes"
    with patch("app.routers.product_photoshoot.upload_base64_to_gcs") as mock_upload:
        mock_upload.return_value = ("test.png", "gs://test-bucket/test.png")
        mock_photoshoot_service.generate_product_background_prompt.return_value = (
            "test prompt"
        )

        # Act
        response = client.post(
            "/product-photoshoot/suggest-prompt",
            json={
                "image_base64": "test_base64",
                "mime_type": "image/png",
            },
        )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "input_image_gcs_uri": "gs://test-bucket/test.png",
        "suggested_prompt": "test prompt",
    }


def test_generate_product_photoshoot_image_success(
    mock_photoshoot_service, mock_storage_client
):
    # Arrange
    mock_photoshoot_service.generate_photoshoot_image_imagen3.return_value = [
        ("gs://test-bucket/test.png", "test.png")
    ]
    with patch("app.routers.product_photoshoot.generate_public_url") as mock_signed_url:
        mock_signed_url.return_value = "https://signed-url.com"

        # Act
        response = client.post(
            "/product-photoshoot/generate-image",
            json={
                "input_image_gcs_uri": "gs://test-bucket/photoshoot-inputs/test.png",
                "prompt": "test prompt",
            },
        )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "input_image_gcs_uri": "gs://test-bucket/photoshoot-inputs/test.png",
        "generated_images": [
            {
                "gcs_uri": "gs://test-bucket/test.png",
                "signed_url": "https://signed-url.com/",
            }
        ],
        "prompt_used": "test prompt",
    }
