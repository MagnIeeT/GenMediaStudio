import pytest
from unittest.mock import patch, MagicMock, mock_open
import datetime

# Import the functions to be tested
from app.gcs_utils import (
    generate_signed_url,
    upload_to_gcs,
    get_image_from_gcs,
    upload_base64_to_gcs,
)
from app.utils import SignedUrlError

# Import Google Cloud classes for type hinting and mocking
from google.auth.credentials import Credentials
from google.auth.impersonated_credentials import Credentials as ImpersonatedCredentials
from google.api_core import exceptions

# --- Pytest Fixtures for Mocks ---


@pytest.fixture
def mock_blob():
    """A mock GCS blob object with default successful behaviors."""
    blob = MagicMock()
    blob.exists.return_value = True
    blob.generate_signed_url.return_value = "http://mock-signed-url.com"
    blob.download_as_bytes.return_value = b"mock image data"
    blob.content_type = "image/png"
    return blob


@pytest.fixture
def mock_storage_client(mock_blob):
    """A mock GCS storage client that is pre-configured to return a mock blob."""
    with patch("google.cloud.storage.Client") as mock_client_class:
        mock_client_instance = mock_client_class.return_value
        mock_bucket = mock_client_instance.bucket.return_value
        mock_bucket.blob.return_value = mock_blob
        yield mock_client_instance


@pytest.fixture
def mock_google_auth():
    """Mocks google.auth.default to return standard credentials."""
    mock_credentials = MagicMock(spec=Credentials)
    mock_credentials.service_account_email = "test-sa@example.com"
    mock_credentials.token = "mock-token"
    with patch("google.auth.default", return_value=(mock_credentials, "test-project")):
        yield mock_credentials


# --- Tests for generate_signed_url ---


@patch("google.auth.transport.requests.Request")
@patch(
    "google.auth.default", return_value=(MagicMock(spec=Credentials), "test-project")
)
def test_generate_signed_url_production(
    mock_auth_default, mock_request, mock_storage_client, mock_blob, monkeypatch
):
    """
    Should generate a URL using IAM signing, including refreshing credentials.
    """
    monkeypatch.delenv("SIGNING_SERVICE_ACCOUNT_EMAIL", raising=False)

    # Configure the mock credentials returned by google.auth.default
    mock_credentials = mock_auth_default.return_value[0]
    mock_credentials.service_account_email = "test-sa@example.com"
    # Simulate that the token is only available after a refresh
    mock_credentials.token = None

    def refresh_side_effect(request):
        mock_credentials.token = "mock-token-after-refresh"

    mock_credentials.refresh.side_effect = refresh_side_effect

    url = generate_signed_url("test-bucket", "test-blob.png")

    assert url == "http://mock-signed-url.com"
    mock_credentials.refresh.assert_called_once_with(mock_request())
    mock_blob.generate_signed_url.assert_called_once_with(
        version="v4",
        expiration=datetime.timedelta(minutes=15),
        method="GET",
        service_account_email="test-sa@example.com",
        access_token="mock-token-after-refresh",
    )


@patch("app.gcs_utils.ImpersonatedCredentials", spec=ImpersonatedCredentials)
def test_generate_signed_url_local_dev(
    mock_impersonated_creds,
    mock_storage_client,
    mock_google_auth,
    mock_blob,
    monkeypatch,
):
    """
    Should generate a URL using impersonation when the env var is set.
    """
    monkeypatch.setenv("SIGNING_SERVICE_ACCOUNT_EMAIL", "impersonated-sa@example.com")

    url = generate_signed_url("test-bucket", "test-blob.png")

    assert url == "http://mock-signed-url.com"
    # Verify impersonation was used
    mock_impersonated_creds.assert_called_once()
    # Verify it was called without production signing parameters
    mock_blob.generate_signed_url.assert_called_once_with(
        version="v4",
        expiration=datetime.timedelta(minutes=15),
        method="GET",
    )


def test_generate_signed_url_blob_not_found(
    mock_storage_client, mock_google_auth, mock_blob
):
    """
    Should raise SignedUrlError if the blob does not exist.
    """
    mock_blob.exists.return_value = False

    with pytest.raises(SignedUrlError, match="Image not found in GCS bucket"):
        generate_signed_url("test-bucket", "non-existent-blob.png")


# --- Tests for upload_to_gcs ---


@patch("os.path.basename", return_value="test_file.txt")
@patch("builtins.open", new_callable=mock_open, read_data=b"test data")
def test_upload_to_gcs(mock_open_file, mock_basename, mock_storage_client, mock_blob):
    """
    Should upload a file and return its name and GCS URI.
    """
    filename, gcs_uri = upload_to_gcs(
        "test-bucket", "local/path.txt", "remote/path.txt"
    )

    mock_blob.upload_from_filename.assert_called_once_with("local/path.txt")
    assert filename == "test_file.txt"
    assert gcs_uri == "gs://test-bucket/remote/path.txt"


# --- Tests for get_image_from_gcs ---


def test_get_image_from_gcs_success(mock_storage_client, mock_blob):
    """
    Should download and return image data and content type successfully.
    """
    image_data, content_type = get_image_from_gcs("test-bucket", "test-image.png")

    mock_storage_client.bucket().blob.assert_called_once_with(
        "generated-images/test-image.png"
    )
    assert image_data.read() == b"mock image data"
    assert content_type == "image/png"


def test_get_image_from_gcs_not_found(mock_storage_client, mock_blob):
    """
    Should return None when the image is not found in GCS.
    """
    mock_blob.download_as_bytes.side_effect = exceptions.NotFound("File not found")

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
    mock_b64decode, mock_guess_ext, mock_uuid, mock_storage_client, mock_blob
):
    """
    Should decode base64, generate a name, upload, and return name/URI.
    """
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
    mock_storage_client.bucket.assert_called_with(bucket_name)

    # Check that blob was created with the generated name
    mock_storage_client.bucket().blob.assert_called_once_with(expected_blob_name)

    # Check that upload_from_string was called on the blob
    mock_blob.upload_from_string.assert_called_once_with(
        b"decoded_image_data", content_type=mime_type
    )

    assert filename == "mockuuid.jpg"
    assert gcs_uri == f"gs://{bucket_name}/{expected_blob_name}"


@patch("base64.b64decode")
def test_upload_base64_to_gcs_success_with_desired_name(
    mock_b64decode, mock_storage_client, mock_blob
):
    """
    Should decode base64, use desired name, upload, and return name/URI.
    """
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
    mock_storage_client.bucket.assert_called_with(bucket_name)
    mock_storage_client.bucket().blob.assert_called_once_with(
        desired_blob_name
    )  # Uses desired_blob_name
    mock_blob.upload_from_string.assert_called_once_with(
        b"decoded_image_data_2", content_type=mime_type
    )

    assert filename == "my-specific-image.png"  # Basename of desired_blob_name
    assert gcs_uri == f"gs://{bucket_name}/{desired_blob_name}"


@patch("base64.b64decode")
def test_upload_base64_to_gcs_decoding_error(mock_b64decode, mock_storage_client):
    """
    Should raise ValueError if base64 decoding fails.
    """
    mock_b64decode.side_effect = Exception("decoding failed")
    base64_string = "invalid-base64"

    with pytest.raises(ValueError, match="Invalid base64 string provided."):
        upload_base64_to_gcs(
            "test-bucket", base64_string, "vton-inputs", mime_type="image/png"
        )


@patch("base64.b64decode")
def test_upload_base64_to_gcs_upload_error(
    mock_b64decode, mock_storage_client, mock_blob
):
    """
    Should raise IOError if GCS upload fails.
    """
    mock_b64decode.return_value = b"some_data"
    mock_blob.upload_from_string.side_effect = Exception("GCS upload failed")
    base64_string = "c29tZV9kYXRh"  # "some_data"

    with pytest.raises(IOError, match="Failed to upload image to GCS bucket"):
        upload_base64_to_gcs(
            "test-bucket", base64_string, "vton-inputs", mime_type="image/png"
        )


def test_upload_base64_to_gcs_name_generation_default_path(
    mock_storage_client, mock_blob, mock_uuid_fixture
):
    """
    Should default to 'vton-inputs/' path if desired_blob_name has no path.
    """
    with patch("base64.b64decode", return_value=b"data"):
        upload_base64_to_gcs(
            "test-bucket",
            "ZGF0YQ==",
            "vton-inputs",
            desired_blob_name="myimage.webp",
            mime_type="image/webp",
        )
        mock_storage_client.bucket().blob.assert_called_once_with(
            "vton-inputs/myimage.webp"
        )


@patch("uuid.uuid4", return_value="mockuuid")
@patch("mimetypes.guess_extension", return_value=None)  # Simulate unknown mime type
@patch("base64.b64decode", return_value=b"data")
def test_upload_base64_to_gcs_name_generation_unknown_mime(
    mock_b64decode, mock_guess_ext, mock_uuid, mock_storage_client, mock_blob
):
    """
    Should default to .png if mime type extension cannot be guessed.
    """
    upload_base64_to_gcs(
        "test-bucket", "ZGF0YQ==", "vton-inputs", mime_type="image/weird"
    )
    # Expected blob name based on mock_uuid and default .png extension
    expected_blob_name = "vton-inputs/mockuuid.png"
    mock_storage_client.bucket().blob.assert_called_once_with(expected_blob_name)
