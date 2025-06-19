import unittest
from unittest.mock import patch, MagicMock
from app.image_generation import generate_image_flash, generate_image_imagen, IMAGEN_MODELS, VertexAIError
from google.api_core import exceptions

class TestImageGeneration(unittest.TestCase):

    @patch('app.image_generation.os.remove')
    @patch('app.image_generation.save_binary_file')
    @patch('app.image_generation.upload_to_gcs')
    @patch('app.image_generation.genai.Client', autospec=True)
    def test_generate_image_flash_success(self, mock_genai_client, mock_upload_gcs, mock_save, mock_remove):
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

    @patch('app.image_generation.genai.Client', autospec=True)
    def test_generate_image_flash_api_error(self, mock_genai_client):
        # Arrange
        mock_client_instance = mock_genai_client.return_value
        mock_client_instance.models.generate_content_stream.side_effect = exceptions.GoogleAPICallError("API Error")

        # Act & Assert
        with self.assertRaises(VertexAIError):
            generate_image_flash('a test prompt', 'a-bucket')

    @patch('app.image_generation.os.remove')
    @patch('app.image_generation.Image.open')
    @patch('app.image_generation.upload_to_gcs')
    @patch('app.image_generation.genai.Client', autospec=True)
    def test_generate_image_imagen_success(self, mock_genai_client, mock_upload_gcs, mock_image_open, mock_remove):
        # Arrange
        mock_image_instance = MagicMock()
        mock_image_open.return_value = mock_image_instance

        mock_result = MagicMock()
        mock_result.generated_images = [MagicMock()]
        mock_result.generated_images[0].image.image_bytes = b'test_image_data'
        
        mock_client_instance = mock_genai_client.return_value
        mock_client_instance.models.generate_images.return_value = mock_result
        mock_client_instance.models.count_tokens.return_value = MagicMock(total_tokens=10)
        
        mock_upload_gcs.return_value = ("test_image.png", "gs://a-bucket/generated-images/test_image.png")

        # Act
        results = generate_image_imagen(
            prompt='a test prompt',
            bucket_name='a-bucket',
            model='imagen4-ultra',
            number_of_images=1,
            aspect_ratio='16:9',
            person_generation='allow_adult',
            add_watermark=False,
            safety_filter_level="block_medium_and_above",
            seed=12345
        )

        # Assert
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0][0], "test_image.png")
        self.assertEqual(results[0][1], "gs://a-bucket/generated-images/test_image.png")
        mock_client_instance.models.generate_images.assert_called_with(
            model=IMAGEN_MODELS['imagen4-ultra'],
            prompt='a test prompt',
            config=unittest.mock.ANY
        )
        mock_image_open.assert_called_once()
        mock_image_instance.save.assert_called_once()
        mock_upload_gcs.assert_called_once()
        mock_remove.assert_called_once()

    def test_generate_image_imagen_seed_with_watermark(self):
        with self.assertRaises(ValueError):
            generate_image_imagen('a test prompt', 'a-bucket', seed=12345, add_watermark=True)

    @patch('app.image_generation.genai.Client', autospec=True)
    def test_generate_image_imagen_api_error(self, mock_genai_client):
        # Arrange
        mock_client_instance = mock_genai_client.return_value
        mock_client_instance.models.count_tokens.return_value = MagicMock(total_tokens=10)
        mock_client_instance.models.generate_images.side_effect = exceptions.GoogleAPICallError("API Error")

        # Act & Assert
        with self.assertRaises(VertexAIError):
            generate_image_imagen('a test prompt', 'a-bucket')

    @patch('app.image_generation.genai.Client', autospec=True)
    def test_generate_image_imagen_token_count_api_error(self, mock_genai_client):
        # Arrange
        mock_client_instance = mock_genai_client.return_value
        mock_client_instance.models.count_tokens.side_effect = exceptions.GoogleAPICallError("API Error")

        # Act & Assert
        with self.assertRaises(VertexAIError):
            generate_image_imagen('a test prompt', 'a-bucket')

    def test_generate_image_imagen_too_many_images(self):
        with self.assertRaises(ValueError):
            generate_image_imagen('a test prompt', 'a-bucket', number_of_images=5)

if __name__ == '__main__':
    unittest.main()