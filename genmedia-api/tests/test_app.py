import pytest
from fastapi.testclient import TestClient
from app import create_app
from unittest.mock import patch, MagicMock
import os
from io import BytesIO
from app.utils import VertexAIError, SignedUrlError

@pytest.fixture
def client():
    # Set a dummy bucket name for testing purposes
    os.environ["GCS_BUCKET_NAME"] = "test-bucket"
    app = create_app()
    with TestClient(app) as client:
        yield client



@patch('app.routes.generate_signed_url', autospec=True)
@patch('app.routes.generate_image_imagen', autospec=True)
def test_generate_image_imagen_endpoint(mock_generate_imagen, mock_generate_url, client):
    # Arrange
    mock_generate_imagen.return_value = [("test_imagen_image.png", "gs://test-bucket/generated-images/test_imagen_image.png")]
    mock_generate_url.return_value = "https://example.com/signed-url"
    
    # Act
    response = client.post('/generate-image', json={
        'prompt': 'an apple',
        'model': 'imagen4',
    })
    
    # Assert
    assert response.status_code == 200
    assert response.json() == {
        'generated_images': [
            {
                'image_url': '/images/test_imagen_image.png',
                'gcs_uri': 'gs://test-bucket/generated-images/test_imagen_image.png',
                'signed_url': 'https://example.com/signed-url'
            }
        ]
    }
    mock_generate_imagen.assert_called_once()
    mock_generate_url.assert_called_once_with("test-bucket", "generated-images/test_imagen_image.png")


@patch('app.routes.generate_image_imagen', autospec=True)
def test_generate_image_seed_with_watermark(mock_generate_imagen, client):
    # Arrange
    mock_generate_imagen.side_effect = ValueError("The 'seed' parameter cannot be used when 'add_watermark' is set to true.")

    # Act
    response = client.post('/generate-image', json={
        'prompt': 'an apple',
        'model': 'imagen4',
        'seed': 12345,
        'add_watermark': True
    })

    # Assert
    assert response.status_code == 400
    assert "The 'seed' parameter cannot be used when 'add_watermark' is set to true." in response.json()['detail']

@patch('app.routes.generate_image_imagen', autospec=True)
def test_generate_image_vertex_api_error(mock_generate_imagen, client):
    # Arrange
    error_details = {'code': 400, 'message': 'Image generation failed...'}
    mock_generate_imagen.side_effect = VertexAIError("Vertex AI API Error", details=error_details)

    # Act
    response = client.post('/generate-image', json={'prompt': 'an apple', 'model': 'imagen4'})

    # Assert
    assert response.status_code == 500
    assert response.json() == {'detail': error_details}

def test_generate_image_missing_params(client):
    # Act
    response = client.post('/generate-image', json={'prompt': 'test'})
    
    # Assert
    assert response.status_code == 422 # FastAPI returns 422 for validation errors

@patch('app.image_generation.genai.Client', autospec=True)
def test_generate_image_invalid_aspect_ratio(mock_genai_client, client):
    # Arrange
    mock_client_instance = mock_genai_client.return_value
    mock_client_instance.models.count_tokens.return_value = MagicMock(total_tokens=10)

    # Act
    response = client.post('/generate-image', json={
        'prompt': 'an apple',
        'model': 'imagen4',
        'aspect_ratio': '2:1'
    })

    # Assert
    assert response.status_code == 422
    assert "Input should be" in response.text

@patch('app.image_generation.genai.Client', autospec=True)
def test_generate_image_prompt_too_long(mock_genai_client, client):
    # Arrange
    mock_client_instance = mock_genai_client.return_value
    mock_client_instance.models.count_tokens.return_value = MagicMock(total_tokens=500)

    # Act
    response = client.post('/generate-image', json={
        'prompt': 'a very long prompt',
        'model': 'imagen4'
    })

    # Assert
    assert response.status_code == 400
    assert 'Prompt is too long' in response.json()['detail']

def test_generate_image_invalid_model(client):
    # Act
    response = client.post('/generate-image', json={'prompt': 'an apple', 'model': 'invalid_model'})

    # Assert
    assert response.status_code == 422
    assert "Input should be" in response.text

@patch('app.routes.generate_image_imagen', autospec=True)
def test_generate_image_generation_fails(mock_generate_imagen, client):
    # Arrange
    mock_generate_imagen.return_value = []

    # Act
    response = client.post('/generate-image', json={'prompt': 'an apple', 'model': 'imagen4'})

    # Assert
    assert response.status_code == 500
    assert 'Failed to generate image' in response.json()['detail']

@patch('app.routes.generate_signed_url', autospec=True)
def test_get_image_success(mock_generate_url, client):
    # Arrange
    mock_generate_url.return_value = "https://example.com/signed-url"

    # Act
    response = client.get('/images/fake_image.png')

    # Assert
    assert response.status_code == 200
    assert response.json() == {"signed_url": "https://example.com/signed-url"}
    mock_generate_url.assert_called_once_with("test-bucket", "generated-images/fake_image.png")

@patch('app.routes.generate_signed_url', autospec=True)
def test_get_image_not_found(mock_generate_url, client):
    # Arrange
    mock_generate_url.return_value = None

    # Act
    response = client.get('/images/non_existent_image.png')

    # Assert
    assert response.status_code == 404
    assert 'Image not found or failed to generate signed URL' in response.json()['detail']


@patch('app.routes.generate_signed_url', autospec=True)
def test_get_image_signed_url_error(mock_generate_url, client):
    # Arrange
    error_message = "Failed to generate signed URL."
    error_details = "Invalid credentials"
    mock_generate_url.side_effect = SignedUrlError(error_message, details=error_details)

    # Act
    response = client.get('/images/any_image.png')

    # Assert
    assert response.status_code == 500
    assert response.json() == {
        "detail": {
            "message": error_message,
            "details": error_details
        }
    }

@patch('app.image_generation.genai.Client', autospec=True)
def test_generate_image_invalid_safety_filter(mock_genai_client, client):
    # Arrange
    mock_client_instance = mock_genai_client.return_value
    mock_client_instance.models.count_tokens.return_value = MagicMock(total_tokens=10)

    # Act
    response = client.post('/generate-image', json={
        'prompt': 'an apple',
        'model': 'imagen4',
        'safety_filter_level': 'invalid_filter'
    })

    # Assert
    assert response.status_code == 422
    assert "Input should be" in response.text

@patch('app.image_generation.genai.Client', autospec=True)
def test_generate_image_invalid_person_generation(mock_genai_client, client):
    # Arrange
    mock_client_instance = mock_genai_client.return_value
    mock_client_instance.models.count_tokens.return_value = MagicMock(total_tokens=10)

    # Act
    response = client.post('/generate-image', json={
        'prompt': 'an apple',
        'model': 'imagen4',
        'person_generation': 'invalid_person_generation'
    })

    # Assert
    assert response.status_code == 422
    assert "Input should be" in response.text

@patch('app.image_generation.genai.Client', autospec=True)
def test_generate_image_invalid_mime_type(mock_genai_client, client):
    # Arrange
    mock_client_instance = mock_genai_client.return_value
    mock_client_instance.models.count_tokens.return_value = MagicMock(total_tokens=10)

    # Act
    response = client.post('/generate-image', json={
        'prompt': 'an apple',
        'model': 'imagen4',
        'output_mime_type': 'invalid_mime_type'
    })

    # Assert
    assert response.status_code == 422
    assert "Input should be" in response.text

@patch('app.image_generation.genai.Client', autospec=True)
def test_generate_image_too_many_images(mock_genai_client, client):
    # Arrange
    mock_client_instance = mock_genai_client.return_value
    mock_client_instance.models.count_tokens.return_value = MagicMock(total_tokens=10)

    # Act
    response = client.post('/generate-image', json={
        'prompt': 'an apple',
        'model': 'imagen4',
        'number_of_images': 5
    })

    # Assert
    assert response.status_code == 400
    assert "Number of images cannot exceed 4." in response.json()['detail']


# --- VTON Endpoint Tests ---

# Base64 encoded minimal valid PNG (1x1 transparent pixel)
SAMPLE_B64_PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="


def test_virtual_try_on_missing_image_fields(client):
    response = client.post("/virtual-try-on", json={
        "person_image": {}, # Missing base64 or gcs_uri
        "product_image": {"gcs_uri": "gs://test/prod.png", "mime_type": "image/png"}
    })
    assert response.status_code == 422 # Pydantic validation error
    assert "Either 'base64' or 'gcs_uri' must be provided for person_image" in response.text

def test_virtual_try_on_both_image_fields(client):
    response = client.post("/virtual-try-on", json={
        "person_image": {"base64": SAMPLE_B64_PNG, "gcs_uri": "gs://test/person.jpg", "mime_type": "image/png"},
        "product_image": {"gcs_uri": "gs://test/prod.png", "mime_type": "image/png"}
    })
    assert response.status_code == 422
    assert "Provide either 'base64' or 'gcs_uri' for person_image, not both" in response.text


@patch('app.routes.upload_base64_to_gcs')
def test_virtual_try_on_base64_missing_mime_type(mock_upload_gcs, client):
    request_data = {
        "person_image": {"base64": SAMPLE_B64_PNG}, # Missing mime_type
        "product_image": {"gcs_uri": "gs://test/prod.png", "mime_type": "image/png"}
    }
    response = client.post("/virtual-try-on", json=request_data)
    assert response.status_code == 422 # Pydantic validation error


@patch('app.routes.upload_base64_to_gcs')
def test_virtual_try_on_gcs_upload_error(mock_upload_gcs, client):
    mock_upload_gcs.side_effect = IOError("Failed to upload to GCS")
    request_data = {
        "person_image": {"base64": SAMPLE_B64_PNG, "mime_type": "image/png"},
        "product_image": {"base64": SAMPLE_B64_PNG, "mime_type": "image/png"},
    }
    response = client.post("/virtual-try-on", json=request_data)
    assert response.status_code == 500
    assert "Failed to upload to GCS" in response.json()["detail"]