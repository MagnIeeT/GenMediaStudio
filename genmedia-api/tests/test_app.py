import pytest
from app import create_app
from unittest.mock import patch, MagicMock
import os
from app.image_generation import VertexAIError

@pytest.fixture
def client():
    # Set a dummy bucket name for testing purposes
    os.environ["GCS_BUCKET_NAME"] = "test-bucket"
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

@patch('app.routes.generate_image_flash', autospec=True)
def test_generate_image_flash_endpoint(mock_generate_flash, client):
    # Arrange
    mock_generate_flash.return_value = ("test_flash_image.png", "gs://test-bucket/generated-images/test_flash_image.png")
    
    # Act
    response = client.post('/generate-image', json={'prompt': 'an apple', 'model': 'flash'})
    
    # Assert
    assert response.status_code == 200
    assert response.json == {
        'generated_images': [
            {
                'image_url': '/images/test_flash_image.png',
                'gcs_uri': 'gs://test-bucket/generated-images/test_flash_image.png'
            }
        ]
    }
    mock_generate_flash.assert_called_once_with('an apple', 'test-bucket')

@patch('app.routes.generate_image_imagen', autospec=True)
def test_generate_image_imagen_endpoint(mock_generate_imagen, client):
    # Arrange
    mock_generate_imagen.return_value = [("test_imagen_image.png", "gs://test-bucket/generated-images/test_imagen_image.png")]
    
    # Act
    response = client.post('/generate-image', json={
        'prompt': 'an apple',
        'model': 'imagen4',
        'number_of_images': 1,
        'aspect_ratio': '1:1',
        'negative_prompt': 'no worms',
        'person_generation': 'dont_allow',
        'safety_filter_level': 'block_only_high',
        'add_watermark': False,
        'output_mime_type': 'image/jpeg',
        'seed': 12345
    })
    
    # Assert
    assert response.status_code == 200
    assert response.json == {
        'generated_images': [
            {
                'image_url': '/images/test_imagen_image.png',
                'gcs_uri': 'gs://test-bucket/generated-images/test_imagen_image.png'
            }
        ]
    }
    mock_generate_imagen.assert_called_once_with(
        prompt='an apple',
        bucket_name='test-bucket',
        model='imagen4',
        number_of_images=1,
        aspect_ratio='1:1',
        negative_prompt='no worms',
        person_generation='dont_allow',
        safety_filter_level='block_only_high',
        add_watermark=False,
        output_mime_type='image/jpeg',
        seed=12345
    )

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
    assert "The 'seed' parameter cannot be used when 'add_watermark' is set to true." in response.json['error']

@patch('app.routes.generate_image_imagen', autospec=True)
def test_generate_image_vertex_api_error(mock_generate_imagen, client):
    # Arrange
    error_details = {'code': 400, 'message': 'Image generation failed...'}
    mock_generate_imagen.side_effect = VertexAIError("Vertex AI API Error", details=error_details)

    # Act
    response = client.post('/generate-image', json={'prompt': 'an apple', 'model': 'imagen4'})

    # Assert
    assert response.status_code == 500
    assert response.json == {'vertex-api-error': error_details}

def test_generate_image_missing_params(client):
    # Act
    response = client.post('/generate-image', json={'prompt': 'test'})
    
    # Assert
    assert response.status_code == 400
    assert 'error' in response.json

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
    assert response.status_code == 400
    assert 'Invalid aspect ratio' in response.json['error']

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
    assert 'Prompt is too long' in response.json['error']

def test_generate_image_invalid_model(client):
    # Act
    response = client.post('/generate-image', json={'prompt': 'an apple', 'model': 'invalid_model'})

    # Assert
    assert response.status_code == 400
    assert 'Invalid model' in response.json['error']

@patch('app.routes.generate_image_imagen', autospec=True)
def test_generate_image_generation_fails(mock_generate_imagen, client):
    # Arrange
    mock_generate_imagen.return_value = []

    # Act
    response = client.post('/generate-image', json={'prompt': 'an apple', 'model': 'imagen4'})

    # Assert
    assert response.status_code == 500
    assert 'Failed to generate image' in response.json['error']

@patch('google.cloud.storage.Client', autospec=True)
def test_get_image_not_found(mock_storage_client, client):
    # Arrange
    mock_blob = MagicMock()
    mock_blob.download_as_bytes.side_effect = Exception("Not Found")
    mock_bucket = MagicMock()
    mock_bucket.blob.return_value = mock_blob
    mock_storage_client.return_value.bucket.return_value = mock_bucket

    # Act
    response = client.get('/images/non_existent_image.png')

    # Assert
    assert response.status_code == 404
    assert 'Image not found' in response.json['error']

def test_require_json_decorator(client):
    # Act
    response = client.post('/generate-image', data="not json", content_type='text/plain')

    # Assert
    assert response.status_code == 400
    assert 'Request must be JSON' in response.json['error']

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
    assert response.status_code == 400
    assert 'Invalid safety_filter_level' in response.json['error']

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
    assert response.status_code == 400
    assert 'Invalid person_generation' in response.json['error']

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
    assert response.status_code == 400
    assert 'Invalid output_mime_type' in response.json['error']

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
    assert "Number of images cannot exceed 4." in response.json['error']