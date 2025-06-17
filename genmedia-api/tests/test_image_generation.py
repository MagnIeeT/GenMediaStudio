
import unittest
from unittest.mock import patch, MagicMock
from app.image_generation import generate_image_flash, generate_image_imagen

class TestImageGeneration(unittest.TestCase):

    @patch('app.image_generation.genai.Client')
    @patch('app.image_generation.upload_to_gcs')
    @patch('app.image_generation.save_binary_file')
    @patch('app.image_generation.os.remove')
    def test_generate_image_flash_success(self, mock_remove, mock_save, mock_upload_gcs, mock_genai_client):
        # Arrange
        mock_chunk = MagicMock()
        mock_chunk.candidates[0].content.parts[0].inline_data.data = b'test_image_data'
        mock_chunk.candidates[0].content.parts[0].inline_data.mime_type = 'image/png'
        
        mock_client_instance = mock_genai_client.return_value
        mock_client_instance.models.generate_content_stream.return_value = [mock_chunk]
        
        mock_upload_gcs.return_value = ("test_image.png", "gs://a-bucket/generated-images/test_image.png")

        # Act
        filename, gcs_uri = generate_image_flash('a test prompt', 'a-bucket')

        # Assert
        self.assertEqual(filename, "test_image.png")
        self.assertEqual(gcs_uri, "gs://a-bucket/generated-images/test_image.png")
        mock_save.assert_called_once()
        mock_upload_gcs.assert_called_once()
        mock_remove.assert_called_once()

    @patch('app.image_generation.genai.Client')
    @patch('app.image_generation.upload_to_gcs')
    @patch('app.image_generation.Image.open')
    @patch('app.image_generation.os.remove')
    def test_generate_image_imagen_success(self, mock_remove, mock_image_open, mock_upload_gcs, mock_genai_client):
        # Arrange
        mock_image_instance = MagicMock()
        mock_image_open.return_value = mock_image_instance

        mock_result = MagicMock()
        mock_result.generated_images = [MagicMock()]
        mock_result.generated_images[0].image.image_bytes = b'test_image_data'
        
        mock_client_instance = mock_genai_client.return_value
        mock_client_instance.models.generate_images.return_value = mock_result
        
        mock_upload_gcs.return_value = ("test_image.jpg", "gs://a-bucket/generated-images/test_image.jpg")

        # Act
        filename, gcs_uri = generate_image_imagen('a test prompt', 'a-bucket')

        # Assert
        self.assertEqual(filename, "test_image.jpg")
        self.assertEqual(gcs_uri, "gs://a-bucket/generated-images/test_image.jpg")
        mock_image_open.assert_called_once()
        mock_image_instance.save.assert_called_once()
        mock_upload_gcs.assert_called_once()
        mock_remove.assert_called_once()

if __name__ == '__main__':
    unittest.main()
