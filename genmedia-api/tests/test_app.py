import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from app import create_app

# A sample 1x1 transparent PNG for testing base64 uploads
SAMPLE_B64_PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="


@pytest.fixture(scope="module")
def client():
    """Create a test client for the app."""
    app = create_app()
    with TestClient(app) as c:
        yield c


# --- Test Photoshoot Endpoints ---





@patch("app.routes.get_photoshoot_bucket_name", return_value="test-bucket")
@patch("app.routes.photoshoot_service.generate_photoshoot_image_imagen3")
@patch("app.routes.generate_signed_url")
def test_generate_image_success(
    mock_generate_signed_url, mock_generate_photoshoot, mock_bucket_name, client
):
    # Arrange
    input_gcs_uri = "gs://test-bucket/photoshoot-inputs/my_product.png"
    generated_gcs_uri = "gs://test-bucket/photoshoot-generated/generated_image.png"
    signed_url = "https://signed.url/generated_image.png"

    mock_generate_photoshoot.return_value = [(generated_gcs_uri, "generated_image.png")]
    mock_generate_signed_url.return_value = signed_url

    request_data = {
        "input_image_gcs_uri": input_gcs_uri,
        "prompt": "A beautiful product shot.",
        "number_of_images": 1,
        "aspect_ratio": "1:1",
        "operation_mode": "background_swap",
        "output_mime_type": "image/png",
    }

    # Act
    response = client.post("/product-photoshoot/generate-image", json=request_data)

    # Assert
    assert response.status_code == 200
    json_response = response.json()
    assert json_response["input_image_gcs_uri"] == input_gcs_uri
    assert len(json_response["generated_images"]) == 1
    assert json_response["generated_images"][0]["gcs_uri"] == generated_gcs_uri
    assert json_response["generated_images"][0]["signed_url"] == signed_url
    mock_generate_photoshoot.assert_called_once()
