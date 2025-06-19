import pytest
from app import create_app
from unittest.mock import patch
import os

@pytest.fixture
def client():
    # Set a dummy bucket name for testing purposes
    os.environ["GCS_BUCKET_NAME"] = "test-bucket"
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

@patch('app.generate_image_flash')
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

@patch('app.generate_image_imagen')
def test_generate_image_imagen_endpoint(mock_generate_imagen, client):
    # Arrange
    mock_generate_imagen.return_value = [("test_imagen_image.jpg", "gs://test-bucket/generated-images/test_imagen_image.jpg")]
    
    # Act
    response = client.post('/generate-image', json={
        'prompt': 'an apple',
        'model': 'imagen4',
        'number_of_images': 1,
        'aspect_ratio': '1:1'
    })
    
    # Assert
    assert response.status_code == 200
    assert response.json == {
        'generated_images': [
            {
                'image_url': '/images/test_imagen_image.jpg',
                'gcs_uri': 'gs://test-bucket/generated-images/test_imagen_image.jpg'
            }
        ]
    }
    mock_generate_imagen.assert_called_once_with(
        prompt='an apple',
        bucket_name='test-bucket',
        model='imagen4',
        number_of_images=1,
        aspect_ratio='1:1',
        negative_prompt='',
        person_generation='allow_all',
        safety_filter_level='block_few',
        add_watermark=True
    )

def test_generate_image_missing_params(client):
    # Act
    response = client.post('/generate-image', json={'prompt': 'test'})
    
    # Assert
    assert response.status_code == 400
    assert 'error' in response.json
