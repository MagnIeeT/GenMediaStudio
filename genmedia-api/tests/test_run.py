import pytest
from unittest.mock import patch
import os
from app.mcp.tools import generate_image_tool, get_image_tool


@pytest.fixture(autouse=True)
def set_env_vars():
    original_value = os.environ.get("GCS_BUCKET_NAME")
    os.environ["GCS_BUCKET_NAME"] = "test-bucket"
    yield
    if original_value is None:
        if "GCS_BUCKET_NAME" in os.environ:
            del os.environ["GCS_BUCKET_NAME"]
    else:
        os.environ["GCS_BUCKET_NAME"] = original_value


@patch("app.mcp.tools.generate_image_imagen", autospec=True)
@patch("app.mcp.tools.generate_signed_url", autospec=True)
def test_generate_image_tool(mock_generate_url, mock_generate_imagen):
    # Arrange
    mock_generate_imagen.return_value = [
        ("test_image.png", "gs://test-bucket/generated-images/test_image.png")
    ]
    mock_generate_url.return_value = "https://example.com/signed-url"

    # Act
    result = generate_image_tool(prompt="a test prompt")

    # Assert
    assert len(result) == 1
    assert result[0] == {
        "image_url": "/images/test_image.png",
        "gcs_uri": "gs://test-bucket/generated-images/test_image.png",
        "signed_url": "https://example.com/signed-url",
    }
    mock_generate_imagen.assert_called_once()
    mock_generate_url.assert_called_once_with(
        "test-bucket", "generated-images/test_image.png"
    )


def test_generate_image_tool_no_bucket():
    # Arrange
    del os.environ["GCS_BUCKET_NAME"]
    # Act & Assert
    with pytest.raises(
        ValueError, match="GCS_BUCKET_NAME environment variable not set"
    ):
        generate_image_tool(prompt="a test")


@patch("app.mcp.tools.generate_signed_url", autospec=True)
def test_get_image_tool_success(mock_generate_url):
    # Arrange
    mock_generate_url.return_value = "https://example.com/signed-url"

    # Act
    result = get_image_tool(filename="test_image.png")

    # Assert
    assert result == {"signed_url": "https://example.com/signed-url"}
    mock_generate_url.assert_called_once_with(
        "test-bucket", "generated-images/test_image.png"
    )


@patch("app.mcp.tools.generate_signed_url", autospec=True)
def test_get_image_tool_not_found(mock_generate_url):
    # Arrange
    mock_generate_url.return_value = None

    # Act
    result = get_image_tool(filename="not_found.png")

    # Assert
    assert result == {"error": "Image not found or failed to generate signed URL"}


def test_get_image_tool_no_bucket():
    # Arrange
    del os.environ["GCS_BUCKET_NAME"]
    # Act & Assert
    with pytest.raises(
        ValueError, match="GCS_BUCKET_NAME environment variable not set"
    ):
        get_image_tool(filename="any.png")
