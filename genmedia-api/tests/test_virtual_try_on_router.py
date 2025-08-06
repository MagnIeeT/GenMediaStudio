import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app import create_app
from app.routers.virtual_try_on import router

app = create_app()
app.include_router(router)
client = TestClient(app)


@pytest.fixture
def mock_vton_service():
    with patch("app.routers.virtual_try_on.vton_s") as mock_service:
        yield mock_service


@pytest.fixture
def mock_gcs_utils():
    with patch("app.routers.virtual_try_on.upload_base64_to_gcs") as mock_upload, patch(
        "app.routers.virtual_try_on.generate_public_url"
    ) as mock_signed_url, patch(
        "app.routers.virtual_try_on.copy_gcs_object_and_get_new_uri"
    ) as mock_copy:
        yield mock_upload, mock_signed_url, mock_copy


@pytest.fixture
def mock_image_generation():
    with patch(
        "app.routers.virtual_try_on.generate_virtual_try_on_image"
    ) as mock_generate:
        yield mock_generate


def test_virtual_try_on_route_success(
    mock_vton_service, mock_gcs_utils, mock_image_generation
):
    # Arrange
    mock_upload, mock_signed_url, mock_copy = mock_gcs_utils
    mock_upload.return_value = ("test.png", "gs://test-bucket/test.png")
    mock_signed_url.return_value = "https://signed-url.com"
    mock_copy.return_value = ("gs://test-bucket/test.png", "test.png")
    mock_image_generation.return_value = ["gs://test-bucket/test.png"]

    # Act
    response = client.post(
        "/virtual-try-on",
        json={
            "person_image": {
                "base64": "test_base64",
                "mime_type": "image/png",
            },
            "product_image": {
                "base64": "test_base64",
                "mime_type": "image/png",
            },
        },
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "original_person_image": {
            "gcs_uri": "gs://test-bucket/test.png",
            "signed_url": "https://signed-url.com/",
        },
        "original_product_image": None,
        "generated_images": [
            {
                "gcs_uri": "gs://test-bucket/test.png",
                "signed_url": "https://signed-url.com/",
            }
        ],
    }
