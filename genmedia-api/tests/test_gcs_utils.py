from unittest.mock import patch, MagicMock, mock_open
from google.api_core import exceptions
from app.gcs_utils import (
    upload_to_gcs,
    upload_base64_to_gcs,
    copy_gcs_object_and_get_new_uri,
    get_image_from_gcs,
    generate_public_url,
    SignedUrlError,
)
import pytest
import os
import base64
import uuid
from io import BytesIO

# --- Fixtures ---


@pytest.fixture
def mock_storage_client():
    with patch("app.gcs_utils.storage.Client") as mock_client:
        # The mock_client is a mock of the class.
        # The code calls Client(), so we need to configure the instance.
        mock_instance = mock_client.return_value
        mock_bucket = mock_instance.bucket.return_value
        mock_blob = mock_bucket.blob.return_value

        # Pre-configure some default behaviors
        mock_blob.download_as_bytes.return_value = b"mock image data"
        mock_blob.content_type = "image/png"
        yield mock_client


# --- Tests for generate_public_url ---


def test_generate_public_url():
    url = generate_public_url("my-bucket", "my-folder/my-file.txt")
    assert url == "https://storage.googleapis.com/my-bucket/my-folder/my-file.txt"


# --- Tests for upload_to_gcs ---


@patch("os.path.basename", return_value="test_file.txt")
@patch("builtins.open", new_callable=mock_open, read_data=b"test data")
def test_upload_to_gcs(mock_open_file, mock_basename, mock_storage_client):
    """
    Should upload a file and return its name and GCS URI.
    """
    mock_blob_instance = mock_storage_client.return_value.bucket.return_value.blob.return_value
    filename, gcs_uri = upload_to_gcs(
        "test-bucket", "local/path.txt", "remote/path.txt"
    )

    mock_blob_instance.upload_from_filename.assert_called_once_with("local/path.txt")
    assert filename == "test_file.txt"
    assert gcs_uri == "gs://test-bucket/remote/path.txt"


# --- Tests for get_image_from_gcs ---


def test_get_image_from_gcs_success(mock_storage_client):
    """
    Should download and return image data and content type successfully.
    """
    image_data, content_type = get_image_from_gcs("test-bucket", "test-image.png")

    mock_storage_client.return_value.bucket.return_value.blob.assert_called_once_with(
        "generated-images/test-image.png"
    )
    assert image_data.read() == b"mock image data"
    assert content_type == "image/png"


def test_get_image_from_gcs_not_found(mock_storage_client):
    """
    Should return None when the image is not found in GCS.
    """
    mock_blob_instance = mock_storage_client.return_value.bucket.return_value.blob.return_value
    mock_blob_instance.download_as_bytes.side_effect = exceptions.NotFound("File not found")

    image_data, content_type = get_image_from_gcs("test-bucket", "not-found.png")

    assert image_data is None
    assert content_type is None


# --- Tests for upload_base64_to_gcs ---


@pytest.fixture
def mock_uuid_fixture():
    """Fixture to mock uuid.uuid4()."""
    with patch("uuid.uuid4") as mock_uuid:
        mock_uuid.return_value = MagicMock(
            hex="mockuuid"
        )  # Ensure it can be part of a filename
        yield mock_uuid


@patch("uuid.uuid4", return_value="mockuuid")
@patch("mimetypes.guess_extension", return_value=".jpg")
@patch("base64.b64decode")
def test_upload_base64_to_gcs_success_no_desired_name(
    mock_b64decode, mock_guess_ext, mock_uuid, mock_storage_client
):
    """
    Should decode base64, generate a name, upload, and return name/URI.
    """
    mock_blob_instance = mock_storage_client.return_value.bucket.return_value.blob.return_value
    mock_b64decode.return_value = b"decoded_image_data"
    base64_string = "aW1hZ2UgZGF0YQ=="  # "image data"
    bucket_name = "test-base64-bucket"
    mime_type = "image/jpeg"

    # Expected blob name based on mock_uuid and mime_type
    expected_blob_name = "vton-inputs/mockuuid.jpg"  # .jpg from image/jpeg

    filename, gcs_uri = upload_base64_to_gcs(
        bucket_name, base64_string, "vton-inputs", mime_type=mime_type
    )

    mock_b64decode.assert_called_once_with(base64_string)
    mock_storage_client.return_value.bucket.assert_called_with(bucket_name)

    # Check that blob was created with the generated name
    mock_storage_client.return_value.bucket.return_value.blob.assert_called_once_with(expected_blob_name)

    # Check that upload_from_string was called on the blob
    mock_blob_instance.upload_from_string.assert_called_once_with(
        b"decoded_image_data", content_type=mime_type
    )

    assert filename == "mockuuid.jpg"
    assert gcs_uri == f"gs://{bucket_name}/{expected_blob_name}"


@patch("base64.b64decode")
def test_upload_base64_to_gcs_success_with_desired_name(
    mock_b64decode, mock_storage_client
):
    """
    Should decode base64, use desired name, upload, and return name/URI.
    """
    mock_blob_instance = mock_storage_client.return_value.bucket.return_value.blob.return_value
    mock_b64decode.return_value = b"decoded_image_data_2"
    base64_string = "dGVzdF9pbWFnZQ=="  # "test_image"
    bucket_name = "test-base64-bucket-2"
    desired_blob_name = "custom-uploads/my-specific-image.png"
    mime_type = "image/png"

    filename, gcs_uri = upload_base64_to_gcs(
        bucket_name,
        base64_string,
        "vton-inputs",
        desired_blob_name=desired_blob_name,
        mime_type=mime_type,
    )

    mock_b64decode.assert_called_once_with(base64_string)
    mock_storage_client.return_value.bucket.assert_called_with(bucket_name)
    mock_storage_client.return_value.bucket.return_value.blob.assert_called_once_with(
        desired_blob_name
    )  # Uses desired_blob_name
    mock_blob_instance.upload_from_string.assert_called_once_with(
        b"decoded_image_data_2", content_type=mime_type
    )

    assert filename == "my-specific-image.png"  # Basename of desired_blob_name
    assert gcs_uri == f"gs://{bucket_name}/{desired_blob_name}"
