import pytest
from unittest.mock import patch, MagicMock
import os
from app.audio_generation import (
    generate_audio_tts,
    parse_audio_mime_type,
    convert_to_wav,
    VertexAIError,
)


@pytest.fixture
def mock_genai_client():
    with patch("app.audio_generation.genai.Client") as mock_client:
        yield mock_client


@pytest.fixture
def mock_upload_to_gcs():
    with patch("app.audio_generation.upload_to_gcs") as mock_upload:
        yield mock_upload


@pytest.fixture
def mock_save_temp_binary_file():
    with patch("app.audio_generation._save_temp_binary_file") as mock_save:
        yield mock_save


@pytest.fixture
def mock_os_remove():
    with patch("os.remove") as mock_remove:
        yield mock_remove


@pytest.mark.skipif(
    not os.environ.get("GEMINI_API_KEY"), reason="GEMINI_API_KEY not set"
)
def test_generate_audio_tts_success(
    mock_genai_client, mock_upload_to_gcs, mock_save_temp_binary_file, mock_os_remove
):
    # Arrange
    mock_client_instance = mock_genai_client.return_value
    mock_stream = MagicMock()
    mock_stream.__iter__.return_value = [
        MagicMock(
            candidates=[
                MagicMock(
                    content=MagicMock(
                        parts=[
                            MagicMock(
                                inline_data=MagicMock(
                                    data=b"test_audio_data",
                                    mime_type="audio/wav",
                                )
                            )
                        ]
                    )
                )
            ]
        )
    ]
    mock_client_instance.models.generate_content_stream.return_value = mock_stream
    mock_upload_to_gcs.return_value = ("test.wav", "gs://test-bucket/test.wav")
    mock_save_temp_binary_file.return_value = "/tmp/test.wav"

    # Act
    filename, gcs_uri = generate_audio_tts("test text", "test style", "test-bucket")

    # Assert
    assert isinstance(filename, str)
    assert filename.endswith(".wav")
    assert gcs_uri == "gs://test-bucket/test.wav"
    mock_genai_client.assert_called_once()
    mock_upload_to_gcs.assert_called_once()
    mock_save_temp_binary_file.assert_called_once()
    mock_os_remove.assert_called_once()


def test_generate_audio_tts_no_api_key():
    with patch.dict("os.environ", {"GEMINI_API_KEY": ""}):
        with pytest.raises(
            ValueError, match="GEMINI_API_KEY environment variable not set."
        ):
            generate_audio_tts("test text", "test style", "test-bucket")


@pytest.mark.skipif(
    not os.environ.get("GEMINI_API_KEY"), reason="GEMINI_API_KEY not set"
)
def test_generate_audio_tts_no_audio_chunks(mock_genai_client):
    # Arrange
    mock_client_instance = mock_genai_client.return_value
    mock_stream = MagicMock()
    mock_stream.__iter__.return_value = []
    mock_client_instance.models.generate_content_stream.return_value = mock_stream

    # Act & Assert
    with pytest.raises(VertexAIError, match="No audio data received from TTS model."):
        generate_audio_tts("test text", "test style", "test-bucket")


def test_parse_audio_mime_type():
    assert parse_audio_mime_type("audio/L16;rate=24000") == {
        "bits_per_sample": 16,
        "rate": 24000,
    }
    assert parse_audio_mime_type("audio/L24;rate=48000") == {
        "bits_per_sample": 24,
        "rate": 48000,
    }
    assert parse_audio_mime_type("audio/mpeg") == {
        "bits_per_sample": 16,
        "rate": 24000,
    }


def test_convert_to_wav():
    # Arrange
    audio_data = b"test_audio_data"
    mime_type = "audio/L16;rate=24000"

    # Act
    wav_data = convert_to_wav(audio_data, mime_type)

    # Assert
    assert wav_data.startswith(b"RIFF")
    assert len(wav_data) == len(audio_data) + 44
