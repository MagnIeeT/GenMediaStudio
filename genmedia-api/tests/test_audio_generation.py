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
