import pytest
from fastapi.testclient import TestClient
from app import create_app
from unittest.mock import patch, MagicMock
import os
from app.utils import VertexAIError, SignedUrlError


@pytest.fixture
def client():
    # Set a dummy bucket name for testing purposes
    os.environ["GCS_BUCKET_NAME"] = "test-bucket"
    app = create_app()
    with TestClient(app) as client:
        yield client


@patch("app.routes.generate_signed_url", autospec=True)
@patch("app.routes.generate_image_imagen", autospec=True)
def test_generate_image_imagen_endpoint(
    mock_generate_imagen, mock_generate_url, client
):
    # Arrange
    mock_generate_imagen.return_value = [
        (
            "test_imagen_image.png",
            "gs://test-bucket/generated-images/test_imagen_image.png",
        )
    ]
    mock_generate_url.return_value = "https://example.com/signed-url"

    # Act
    response = client.post(
        "/generate-image",
        json={
            "prompt": "an apple",
            "model": "imagen4",
        },
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "generated_images": [
            {
                "image_url": "/images/test_imagen_image.png",
                "gcs_uri": "gs://test-bucket/generated-images/test_imagen_image.png",
                "signed_url": "https://example.com/signed-url",
            }
        ]
    }
    mock_generate_imagen.assert_called_once()
    mock_generate_url.assert_called_once_with(
        "test-bucket", "generated-images/test_imagen_image.png"
    )


@patch("app.routes.generate_image_imagen", autospec=True)
def test_generate_image_seed_with_watermark(mock_generate_imagen, client):
    # Arrange
    mock_generate_imagen.side_effect = ValueError(
        "The 'seed' parameter cannot be used when 'add_watermark' is set to true."
    )

    # Act
    response = client.post(
        "/generate-image",
        json={
            "prompt": "an apple",
            "model": "imagen4",
            "seed": 12345,
            "add_watermark": True,
        },
    )

    # Assert
    assert response.status_code == 400
    assert (
        "The 'seed' parameter cannot be used when 'add_watermark' is set to true."
        in response.json()["detail"]
    )


@patch("app.routes.generate_image_imagen", autospec=True)
def test_generate_image_vertex_api_error(mock_generate_imagen, client):
    # Arrange
    error_details = {"code": 400, "message": "Image generation failed..."}
    mock_generate_imagen.side_effect = VertexAIError(
        "Vertex AI API Error", details=error_details
    )

    # Act
    response = client.post(
        "/generate-image", json={"prompt": "an apple", "model": "imagen4"}
    )

    # Assert
    assert response.status_code == 500
    assert response.json() == {"detail": error_details}


def test_generate_image_missing_params(client):
    # Act
    response = client.post("/generate-image", json={"prompt": "test"})

    # Assert
    assert response.status_code == 422  # FastAPI returns 422 for validation errors


@patch("app.image_generation.genai.Client", autospec=True)
def test_generate_image_invalid_aspect_ratio(mock_genai_client, client):
    # Arrange
    mock_client_instance = mock_genai_client.return_value
    mock_client_instance.models.count_tokens.return_value = MagicMock(total_tokens=10)

    # Act
    response = client.post(
        "/generate-image",
        json={"prompt": "an apple", "model": "imagen4", "aspect_ratio": "2:1"},
    )

    # Assert
    assert response.status_code == 422
    assert "Input should be" in response.text


@patch("app.image_generation.genai.Client", autospec=True)
def test_generate_image_prompt_too_long(mock_genai_client, client):
    # Arrange
    mock_client_instance = mock_genai_client.return_value
    mock_client_instance.models.count_tokens.return_value = MagicMock(total_tokens=500)

    # Act
    response = client.post(
        "/generate-image", json={"prompt": "a very long prompt", "model": "imagen4"}
    )

    # Assert
    assert response.status_code == 400
    assert "Prompt is too long" in response.json()["detail"]


def test_generate_image_invalid_model(client):
    # Act
    response = client.post(
        "/generate-image", json={"prompt": "an apple", "model": "invalid_model"}
    )

    # Assert
    assert response.status_code == 422
    assert "Input should be" in response.text


@patch("app.routes.generate_image_imagen", autospec=True)
def test_generate_image_generation_fails(mock_generate_imagen, client):
    # Arrange
    mock_generate_imagen.return_value = []

    # Act
    response = client.post(
        "/generate-image", json={"prompt": "an apple", "model": "imagen4"}
    )

    # Assert
    assert response.status_code == 500
    assert "Failed to generate image" in response.json()["detail"]


@patch("app.routes.generate_signed_url", autospec=True)
def test_get_image_success(mock_generate_url, client):
    # Arrange
    mock_generate_url.return_value = "https://example.com/signed-url"

    # Act
    response = client.get("/images/fake_image.png")

    # Assert
    assert response.status_code == 200
    assert response.json() == {"signed_url": "https://example.com/signed-url"}
    mock_generate_url.assert_called_once_with(
        "test-bucket", "generated-images/fake_image.png"
    )


@patch("app.routes.generate_signed_url", autospec=True)
def test_get_image_not_found(mock_generate_url, client):
    # Arrange
    mock_generate_url.return_value = None

    # Act
    response = client.get("/images/non_existent_image.png")

    # Assert
    assert response.status_code == 404
    assert (
        "Image not found" in response.json()["detail"]
    )


@patch("app.routes.generate_signed_url", autospec=True)
def test_get_image_signed_url_error(mock_generate_url, client):
    # Arrange
    error_message = "Failed to generate signed URL."
    error_details = "Invalid credentials"
    mock_generate_url.side_effect = SignedUrlError(error_message, details=error_details)

    # Act
    response = client.get("/images/any_image.png")

    # Assert
    assert response.status_code == 500
    assert response.json() == {
        "detail": {"message": error_message, "details": error_details}
    }


@patch("app.image_generation.genai.Client", autospec=True)
def test_generate_image_invalid_safety_filter(mock_genai_client, client):
    # Arrange
    mock_client_instance = mock_genai_client.return_value
    mock_client_instance.models.count_tokens.return_value = MagicMock(total_tokens=10)

    # Act
    response = client.post(
        "/generate-image",
        json={
            "prompt": "an apple",
            "model": "imagen4",
            "safety_filter_level": "invalid_filter",
        },
    )

    # Assert
    assert response.status_code == 422
    assert "Input should be" in response.text


@patch("app.image_generation.genai.Client", autospec=True)
def test_generate_image_invalid_person_generation(mock_genai_client, client):
    # Arrange
    mock_client_instance = mock_genai_client.return_value
    mock_client_instance.models.count_tokens.return_value = MagicMock(total_tokens=10)

    # Act
    response = client.post(
        "/generate-image",
        json={
            "prompt": "an apple",
            "model": "imagen4",
            "person_generation": "invalid_person_generation",
        },
    )

    # Assert
    assert response.status_code == 422
    assert "Input should be" in response.text


@patch("app.image_generation.genai.Client", autospec=True)
def test_generate_image_invalid_mime_type(mock_genai_client, client):
    # Arrange
    mock_client_instance = mock_genai_client.return_value
    mock_client_instance.models.count_tokens.return_value = MagicMock(total_tokens=10)

    # Act
    response = client.post(
        "/generate-image",
        json={
            "prompt": "an apple",
            "model": "imagen4",
            "output_mime_type": "invalid_mime_type",
        },
    )

    # Assert
    assert response.status_code == 422
    assert "Input should be" in response.text


@patch("app.image_generation.genai.Client", autospec=True)
def test_generate_image_too_many_images(mock_genai_client, client):
    # Arrange
    mock_client_instance = mock_genai_client.return_value
    mock_client_instance.models.count_tokens.return_value = MagicMock(total_tokens=10)

    # Act
    response = client.post(
        "/generate-image",
        json={"prompt": "an apple", "model": "imagen4", "number_of_images": 5},
    )

    # Assert
    assert response.status_code == 400
    assert "Number of images cannot exceed 4." in response.json()["detail"]


# --- VTON Endpoint Tests ---

# Base64 encoded minimal valid PNG (1x1 transparent pixel)
SAMPLE_B64_PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="


@patch("app.routes.generate_signed_url")
@patch("app.routes.upload_base64_to_gcs")
@patch("app.routes.generate_virtual_try_on_image")
def test_virtual_try_on_gcs_uris_success(
    mock_vton_service, mock_upload_gcs, mock_signed_url, client
):
    # Arrange
    mock_vton_service.return_value = [
        "gs://test-bucket/vton-generated-images/generated1.png"
    ]
    mock_signed_url.return_value = "https://signed.url/generated1.png"

    request_data = {
        "person_image": {
            "gcs_uri": "gs://test-bucket/person/person.jpg",
            "mime_type": "image/jpeg",
        },
        "product_image": {
            "gcs_uri": "gs://test-bucket/product/product.png",
            "mime_type": "image/png",
        },
        "sample_count": 1,
    }

    # Act
    response = client.post("/virtual-try-on", json=request_data)

    # Assert
    assert response.status_code == 200
    json_response = response.json()
    assert json_response["original_person_image"] is None  # No base64 upload for person
    assert (
        json_response["original_product_image"] is None
    )  # No base64 upload for product
    assert len(json_response["generated_images"]) == 1
    assert (
        json_response["generated_images"][0]["gcs_uri"]
        == "gs://test-bucket/vton-generated-images/generated1.png"
    )
    assert (
        json_response["generated_images"][0]["signed_url"]
        == "https://signed.url/generated1.png"
    )

    mock_vton_service.assert_called_once()
    call_args = mock_vton_service.call_args[0]  # Positional arguments
    call_kwargs = mock_vton_service.call_args.kwargs
    if len(call_args) == 5:
        assert (
            call_args[0] == "gs://test-bucket/person/person.jpg"
        )  # person_image_gcs_uri
        assert call_args[1] == "image/jpeg"  # person_image_mime_type
        assert (
            call_args[2] == "gs://test-bucket/product/product.png"
        )  # product_image_gcs_uri
        assert call_args[3] == "image/png"  # product_image_mime_type
        assert call_args[4].sampleCount == 1
    else:
        assert (
            call_kwargs["person_image_gcs_uri"] == "gs://test-bucket/person/person.jpg"
        )
        assert call_kwargs["person_image_mime_type"] == "image/jpeg"
        assert (
            call_kwargs["product_image_gcs_uri"]
            == "gs://test-bucket/product/product.png"
        )
        assert call_kwargs["product_image_mime_type"] == "image/png"
        assert call_kwargs["params"].sampleCount == 1

    mock_upload_gcs.assert_not_called()  # No base64 inputs
    mock_signed_url.assert_called_once_with(
        "test-bucket", "vton-generated-images/generated1.png"
    )


@patch("app.routes.generate_signed_url")
@patch("app.routes.upload_base64_to_gcs")
@patch("app.routes.generate_virtual_try_on_image")
def test_virtual_try_on_base64_inputs_success(
    mock_vton_service, mock_upload_gcs, mock_signed_url, client
):
    # Arrange
    # Mock upload_base64_to_gcs to return different URIs for person and product
    mock_upload_gcs.side_effect = [
        ("person_uploaded.png", "gs://test-bucket/vton-inputs/person_uploaded.png"),
        ("product_uploaded.png", "gs://test-bucket/vton-inputs/product_uploaded.png"),
    ]
    mock_vton_service.return_value = [
        "gs://test-bucket/vton-generated-images/generated_b64.png"
    ]

    # Mock generate_signed_url to return different URLs based on blob name
    def signed_url_side_effect(bucket, blob_name):
        if "person_uploaded.png" in blob_name:
            return "https://signed.url/person_uploaded.png"
        elif "product_uploaded.png" in blob_name:
            return "https://signed.url/product_uploaded.png"
        elif "generated_b64.png" in blob_name:
            return "https://signed.url/generated_b64.png"
        return "https://signed.url/default.png"

    mock_signed_url.side_effect = signed_url_side_effect

    request_data = {
        "person_image": {"base64": SAMPLE_B64_PNG, "mime_type": "image/png"},
        "product_image": {"base64": SAMPLE_B64_PNG, "mime_type": "image/png"},
    }

    # Act
    response = client.post("/virtual-try-on", json=request_data)

    # Assert
    assert response.status_code == 200
    json_response = response.json()

    assert (
        json_response["original_person_image"]["gcs_uri"]
        == "gs://test-bucket/vton-inputs/person_uploaded.png"
    )
    assert (
        json_response["original_person_image"]["signed_url"]
        == "https://signed.url/person_uploaded.png"
    )
    assert (
        json_response["original_product_image"]["gcs_uri"]
        == "gs://test-bucket/vton-inputs/product_uploaded.png"
    )
    assert (
        json_response["original_product_image"]["signed_url"]
        == "https://signed.url/product_uploaded.png"
    )

    assert len(json_response["generated_images"]) == 1
    assert (
        json_response["generated_images"][0]["gcs_uri"]
        == "gs://test-bucket/vton-generated-images/generated_b64.png"
    )
    assert (
        json_response["generated_images"][0]["signed_url"]
        == "https://signed.url/generated_b64.png"
    )

    assert mock_upload_gcs.call_count == 2
    mock_upload_gcs.assert_any_call(
        "test-bucket", SAMPLE_B64_PNG, mime_type="image/png"
    )

    mock_vton_service.assert_called_once()
    call_args = mock_vton_service.call_args[0]
    call_kwargs = mock_vton_service.call_args.kwargs
    if len(call_args) == 5:
        assert call_args[0] == "gs://test-bucket/vton-inputs/person_uploaded.png"
        assert call_args[2] == "gs://test-bucket/vton-inputs/product_uploaded.png"
    else:
        assert (
            call_kwargs["person_image_gcs_uri"]
            == "gs://test-bucket/vton-inputs/person_uploaded.png"
        )
        assert (
            call_kwargs["product_image_gcs_uri"]
            == "gs://test-bucket/vton-inputs/product_uploaded.png"
        )

    assert mock_signed_url.call_count == 3


def test_virtual_try_on_missing_image_fields(client):
    response = client.post(
        "/virtual-try-on",
        json={
            "person_image": {},  # Missing base64 or gcs_uri
            "product_image": {
                "gcs_uri": "gs://test/prod.png",
                "mime_type": "image/png",
            },
        },
    )
    assert response.status_code == 422  # Pydantic validation error
    assert (
        "Either 'base64' or 'gcs_uri' must be provided for person_image"
        in response.text
    )


def test_virtual_try_on_both_image_fields(client):
    response = client.post(
        "/virtual-try-on",
        json={
            "person_image": {
                "base64": SAMPLE_B64_PNG,
                "gcs_uri": "gs://test/person.jpg",
                "mime_type": "image/png",
            },
            "product_image": {
                "gcs_uri": "gs://test/prod.png",
                "mime_type": "image/png",
            },
        },
    )
    assert response.status_code == 422
    assert (
        "Provide either 'base64' or 'gcs_uri' for person_image, not both"
        in response.text
    )


@patch("app.routes.upload_base64_to_gcs")
def test_virtual_try_on_base64_missing_mime_type(mock_upload_gcs, client):
    request_data = {
        "person_image": {"base64": SAMPLE_B64_PNG},  # Missing mime_type
        "product_image": {"gcs_uri": "gs://test/prod.png", "mime_type": "image/png"},
    }
    response = client.post("/virtual-try-on", json=request_data)
    assert response.status_code == 422  # Pydantic validation error


@patch("app.routes.generate_virtual_try_on_image")
def test_virtual_try_on_vton_service_error(mock_vton_service, client):
    mock_vton_service.side_effect = VertexAIError(
        "VTON API exploded", details={"msg": "boom"}
    )
    request_data = {
        "person_image": {
            "gcs_uri": "gs://test-bucket/person.jpg",
            "mime_type": "image/jpeg",
        },
        "product_image": {
            "gcs_uri": "gs://test-bucket/product.png",
            "mime_type": "image/png",
        },
    }
    response = client.post("/virtual-try-on", json=request_data)
    assert response.status_code == 500
    assert response.json()["detail"] == {"msg": "boom"}


@patch("app.routes.upload_base64_to_gcs")
def test_virtual_try_on_gcs_upload_error(mock_upload_gcs, client):
    mock_upload_gcs.side_effect = IOError("Failed to upload to GCS")
    request_data = {
        "person_image": {"base64": SAMPLE_B64_PNG, "mime_type": "image/png"},
        "product_image": {"base64": SAMPLE_B64_PNG, "mime_type": "image/png"},
    }
    response = client.post("/virtual-try-on", json=request_data)
    assert response.status_code == 500
    assert "Failed to upload to GCS" in response.json()["detail"]


@patch("app.routes.generate_signed_url")
@patch("app.routes.generate_virtual_try_on_image")
def test_virtual_try_on_signed_url_error(mock_vton_service, mock_signed_url, client):
    mock_vton_service.return_value = [
        "gs://test-bucket/vton-generated-images/generated.png"
    ]
    mock_signed_url.side_effect = SignedUrlError("Signing failed", details="key issue")
    request_data = {
        "person_image": {
            "gcs_uri": "gs://test-bucket/person.jpg",
            "mime_type": "image/jpeg",
        },
        "product_image": {
            "gcs_uri": "gs://test-bucket/product.png",
            "mime_type": "image/png",
        },
    }
    response = client.post("/virtual-try-on", json=request_data)
    assert response.status_code == 500
    assert (
        response.json()["detail"] == "key issue"
    )  # SignedUrlError details are passed through


@patch("app.routes.generate_virtual_try_on_image")
def test_virtual_try_on_no_images_generated(mock_vton_service, client):
    mock_vton_service.return_value = []  # VTON service returns no images
    request_data = {
        "person_image": {
            "gcs_uri": "gs://test-bucket/person.jpg",
            "mime_type": "image/jpeg",
        },
        "product_image": {
            "gcs_uri": "gs://test-bucket/product.png",
            "mime_type": "image/png",
        },
    }
    response = client.post("/virtual-try-on", json=request_data)
    assert response.status_code == 500  # As per current logic, this is an error
    assert "VTON processing failed to produce images" in response.json()["detail"]