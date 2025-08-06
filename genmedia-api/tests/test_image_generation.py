import unittest
from unittest.mock import patch, MagicMock
from app.image_generation import generate_image_imagen, IMAGEN_MODELS, VertexAIError
from google.api_core import exceptions
import requests
import pytest
from app.image_generation import (
    generate_virtual_try_on_image,
    VtonParameters,
    VtonApiResponse,
    VtonPrediction,
)


class TestImageGeneration(unittest.TestCase):
    @patch("app.image_generation.os.remove")
    @patch("app.image_generation.Image.open")
    @patch("app.image_generation.upload_to_gcs")
    @patch("app.image_generation.genai.Client", autospec=True)
    def test_generate_image_imagen_success(
        self, mock_genai_client, mock_upload_gcs, mock_image_open, mock_remove
    ):
        # Arrange
        mock_image_instance = MagicMock()
        mock_image_open.return_value = mock_image_instance

        mock_result = MagicMock()
        mock_result.generated_images = [MagicMock()]
        mock_result.generated_images[0].image.image_bytes = b"test_image_data"

        mock_client_instance = mock_genai_client.return_value
        mock_client_instance.models.generate_images.return_value = mock_result
        mock_client_instance.models.count_tokens.return_value = MagicMock(
            total_tokens=10
        )

        mock_upload_gcs.return_value = (
            "test_image.png",
            "gs://a-bucket/generated-images/test_image.png",
        )

        # Act
        results = generate_image_imagen(
            prompt="a test prompt",
            bucket_name="a-bucket",
            model="imagen4-ultra",
            number_of_images=1,
            aspect_ratio="16:9",
            person_generation="allow_adult",
            add_watermark=False,
            safety_filter_level="block_medium_and_above",
            seed=12345,
        )

        # Assert
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0][0], "test_image.png")
        self.assertEqual(results[0][1], "gs://a-bucket/generated-images/test_image.png")
        mock_client_instance.models.generate_images.assert_called_with(
            model=IMAGEN_MODELS["imagen4-ultra"],
            prompt="a test prompt",
            config=unittest.mock.ANY,
        )
        mock_image_open.assert_called_once()
        mock_image_instance.save.assert_called_once()
        mock_upload_gcs.assert_called_once()
        mock_remove.assert_called_once()

    def test_generate_image_imagen_seed_with_watermark(self):
        with self.assertRaises(ValueError):
            generate_image_imagen(
                "a test prompt", "a-bucket", seed=12345, add_watermark=True
            )

    @patch("app.image_generation.genai.Client", autospec=True)
    def test_generate_image_imagen_api_error(self, mock_genai_client):
        # Arrange
        mock_client_instance = mock_genai_client.return_value
        mock_client_instance.models.count_tokens.return_value = MagicMock(
            total_tokens=10
        )
        mock_client_instance.models.generate_images.side_effect = (
            exceptions.GoogleAPICallError("API Error")
        )

        # Act & Assert
        with self.assertRaises(VertexAIError):
            generate_image_imagen("a test prompt", "a-bucket")

    @patch("app.image_generation.genai.Client", autospec=True)
    def test_generate_image_imagen_token_count_api_error(self, mock_genai_client):
        # Arrange
        mock_client_instance = mock_genai_client.return_value
        mock_client_instance.models.count_tokens.side_effect = (
            exceptions.GoogleAPICallError("API Error")
        )

        # Act & Assert
        with self.assertRaises(VertexAIError):
            generate_image_imagen("a test prompt", "a-bucket")

    def test_generate_image_imagen_too_many_images(self):
        with self.assertRaises(ValueError):
            generate_image_imagen("a test prompt", "a-bucket", number_of_images=5)


# --- Tests for VTON ---


@pytest.fixture
def mock_env_vars(monkeypatch):
    monkeypatch.setenv("GCP_PROJECT_ID", "test-project")
    monkeypatch.setenv("GCP_LOCATION", "us-central1")
    monkeypatch.setenv("GCS_BUCKET_NAME", "test-bucket")


@pytest.fixture
def mock_google_auth_default():
    with patch("google.auth.default") as mock_auth:
        mock_creds = MagicMock()
        mock_creds.token = "mock-access-token"
        mock_auth.return_value = (mock_creds, "test-project")
        yield mock_auth


@pytest.fixture
def mock_requests_post():
    with patch("requests.post") as mock_post:
        yield mock_post


@pytest.fixture
def mock_upload_base64_to_gcs():
    with patch("app.image_generation.upload_base64_to_gcs") as mock_upload:
        # Make it return a tuple (filename, gcs_uri)
        mock_upload.return_value = (
            "generated_image.png",
            "gs://test-bucket/vton-generated-images/generated_image.png",
        )
        yield mock_upload


@pytest.mark.asyncio
async def test_generate_virtual_try_on_image_success(
    mock_env_vars,
    mock_google_auth_default,
    mock_requests_post,
    mock_upload_base64_to_gcs,
):
    # Arrange
    mock_response = MagicMock()
    mock_response.status_code = 200
    vton_prediction = VtonPrediction(
        mimeType="image/png", bytesBase64Encoded="dGVzdF9pbWFnZQ=="
    )  # "test_image"
    vton_api_response = VtonApiResponse(predictions=[vton_prediction])
    mock_response.content = vton_api_response.model_dump_json().encode("utf-8")
    mock_response.json.return_value = (
        vton_api_response.model_dump()
    )  # For error parsing if needed
    mock_requests_post.return_value = mock_response

    params = VtonParameters(sampleCount=1)
    person_uri = "gs://test-bucket/person.jpg"
    person_mime = "image/jpeg"
    product_uri = "gs://test-bucket/product.png"
    product_mime = "image/png"

    # Act
    result_gcs_uris = await generate_virtual_try_on_image(
        person_image_gcs_uri=person_uri,
        person_image_mime_type=person_mime,
        product_image_gcs_uri=product_uri,
        product_image_mime_type=product_mime,
        params=params,
    )

    # Assert
    mock_requests_post.assert_called_once()
    args, kwargs = mock_requests_post.call_args
    assert "virtual-try-on-preview-08-04:predict" in args[0]  # Check URL
    assert kwargs["headers"]["Authorization"] == "Bearer mock-access-token"

    # Check payload structure (simplified check)
    payload_json = kwargs["data"]
    import json

    payload = json.loads(payload_json)
    assert payload["instances"][0]["personImage"]["image"]["gcsUri"] == person_uri
    assert payload["instances"][0]["productImages"][0]["image"]["gcsUri"] == product_uri
    assert payload["parameters"]["sampleCount"] == 1

    mock_upload_base64_to_gcs.assert_called_once_with(
        bucket_name="test-bucket",
        base64_string="dGVzdF9pbWFnZQ==",
        default_folder="vton-generated-images",
        desired_blob_name=unittest.mock.ANY,  # Path is generated with UUID
        mime_type="image/png",
    )
    assert len(result_gcs_uris) == 1
    assert (
        result_gcs_uris[0]
        == "gs://test-bucket/vton-generated-images/generated_image.png"
    )


@pytest.mark.asyncio
async def test_generate_virtual_try_on_image_missing_env_vars(monkeypatch):
    monkeypatch.delenv("GCP_PROJECT_ID", raising=False)
    monkeypatch.setenv("GCP_LOCATION", "us-central1")
    monkeypatch.setenv("GCS_BUCKET_NAME", "test-bucket")

    with pytest.raises(ValueError, match="Missing required environment variables"):
        await generate_virtual_try_on_image(
            "gs://p", "image/png", "gs://pr", "image/png", VtonParameters()
        )


@pytest.mark.asyncio
async def test_generate_virtual_try_on_image_auth_failure(
    mock_env_vars, mock_google_auth_default
):
    mock_google_auth_default.side_effect = Exception("Auth failed")
    with pytest.raises(
        VertexAIError, match="Failed to get application default credentials"
    ):
        await generate_virtual_try_on_image(
            "gs://p", "image/png", "gs://pr", "image/png", VtonParameters()
        )


@pytest.mark.asyncio
async def test_generate_virtual_try_on_image_api_http_error(
    mock_env_vars, mock_google_auth_default, mock_requests_post
):
    mock_response = MagicMock()
    mock_response.status_code = 400
    mock_response.json.return_value = {"error": {"message": "Bad request details"}}
    mock_response.text = (
        '{"error": {"message": "Bad request details"}}'  # for when .json() fails
    )
    http_error = requests.exceptions.HTTPError("HTTP Error")
    http_error.response = mock_response
    mock_requests_post.side_effect = http_error

    with pytest.raises(VertexAIError, match="VTON API request failed with status 400"):
        await generate_virtual_try_on_image(
            "gs://p", "image/png", "gs://pr", "image/png", VtonParameters()
        )


@pytest.mark.asyncio
async def test_generate_virtual_try_on_image_api_request_error(
    mock_env_vars, mock_google_auth_default, mock_requests_post
):
    mock_requests_post.side_effect = requests.exceptions.RequestException(
        "Network Error"
    )

    with pytest.raises(
        VertexAIError, match="VTON API request failed due to a network issue"
    ):
        await generate_virtual_try_on_image(
            "gs://p", "image/png", "gs://pr", "image/png", VtonParameters()
        )


@pytest.mark.asyncio
async def test_generate_virtual_try_on_image_no_predictions(
    mock_env_vars,
    mock_google_auth_default,
    mock_requests_post,
    mock_upload_base64_to_gcs,
):
    mock_response = MagicMock()
    mock_response.status_code = 200
    vton_api_response = VtonApiResponse(predictions=[])  # Empty predictions
    mock_response.content = vton_api_response.model_dump_json().encode("utf-8")
    mock_requests_post.return_value = mock_response

    results = await generate_virtual_try_on_image(
        "gs://p", "image/png", "gs://pr", "image/png", VtonParameters()
    )
    assert results == []
    mock_upload_base64_to_gcs.assert_not_called()


if __name__ == "__main__":
    unittest.main()
