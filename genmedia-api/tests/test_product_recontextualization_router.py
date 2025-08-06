import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from app import create_app
from app.routers.product_recontextualization import router

app = create_app()
app.include_router(router)
client = TestClient(app)


@pytest.fixture
def mock_recontext_service():
    with patch("app.routers.product_recontextualization.recontext_s") as mock_service:
        yield mock_service


@pytest.fixture
def mock_gcs_utils():
    with patch(
        "app.routers.product_recontextualization.upload_base64_to_gcs"
    ) as mock_upload, patch(
        "app.routers.product_recontextualization.generate_public_url"
    ) as mock_signed_url, patch(
        "app.routers.product_recontextualization.copy_gcs_object_and_get_new_uri"
    ) as mock_copy:
        yield mock_upload, mock_signed_url, mock_copy


@pytest.fixture
def mock_requests():
    with patch("app.routers.product_recontextualization.requests") as mock_requests:
        yield mock_requests


def test_product_recontext_route_success(
    mock_recontext_service, mock_gcs_utils, mock_requests
):
    # Arrange
    mock_upload, mock_signed_url, mock_copy = mock_gcs_utils
    mock_upload.return_value = ("test.png", "gs://test-bucket/test.png")
    mock_signed_url.return_value = "https://signed-url.com"
    mock_copy.return_value = ("gs://test-bucket/test.png", "test.png")

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "predictions": [
            {
                "bytesBase64Encoded": "test_base64",
                "mimeType": "image/png",
            }
        ]
    }
    mock_requests.post.return_value = mock_response

    # Act
    response = client.post(
        "/product-recontext",
        json={
            "prompt": "test prompt",
            "product_images": [
                {
                    "base64": "test_base64",
                    "mime_type": "image/png",
                }
            ],
        },
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "generated_images": [
            {
                "gcs_uri": "gs://test-bucket/test.png",
                "signed_url": "https://signed-url.com/",
            }
        ],
        "input_images": [
            {
                "gcs_uri": "gs://test-bucket/test.png",
                "signed_url": "https://signed-url.com/",
            }
        ],
    }
