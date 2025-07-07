import pytest
from unittest.mock import patch, MagicMock, mock_open
import datetime

# Import the functions to be tested
from app.gcs_utils import generate_signed_url, upload_to_gcs, get_image_from_gcs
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
    blob.download_as_bytes.return_value = b'mock image data'
    blob.content_type = 'image/png'
    return blob

@pytest.fixture
def mock_storage_client(mock_blob):
    """A mock GCS storage client that is pre-configured to return a mock blob."""
    with patch('google.cloud.storage.Client') as mock_client_class:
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
    with patch('google.auth.default', return_value=(mock_credentials, 'test-project')) as mock_auth:
        yield mock_credentials

# --- Tests for generate_signed_url ---

@patch('google.auth.transport.requests.Request')
@patch('google.auth.default', return_value=(MagicMock(spec=Credentials), 'test-project'))
def test_generate_signed_url_production(mock_auth_default, mock_request, mock_storage_client, mock_blob, monkeypatch):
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

@patch('app.gcs_utils.ImpersonatedCredentials', spec=ImpersonatedCredentials)
def test_generate_signed_url_local_dev(mock_impersonated_creds, mock_storage_client, mock_google_auth, mock_blob, monkeypatch):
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

def test_generate_signed_url_blob_not_found(mock_storage_client, mock_google_auth, mock_blob):
    """
    Should raise SignedUrlError if the blob does not exist.
    """
    mock_blob.exists.return_value = False
    
    with pytest.raises(SignedUrlError, match="Image not found in GCS bucket"):
        generate_signed_url("test-bucket", "non-existent-blob.png")

# --- Tests for upload_to_gcs ---

@patch('os.path.basename', return_value='test_file.txt')
@patch('builtins.open', new_callable=mock_open, read_data=b'test data')
def test_upload_to_gcs(mock_open_file, mock_basename, mock_storage_client, mock_blob):
    """
    Should upload a file and return its name and GCS URI.
    """
    filename, gcs_uri = upload_to_gcs("test-bucket", "local/path.txt", "remote/path.txt")

    mock_blob.upload_from_filename.assert_called_once_with("local/path.txt")
    assert filename == "test_file.txt"
    assert gcs_uri == "gs://test-bucket/remote/path.txt"

# --- Tests for get_image_from_gcs ---

def test_get_image_from_gcs_success(mock_storage_client, mock_blob):
    """
    Should download and return image data and content type successfully.
    """
    image_data, content_type = get_image_from_gcs("test-bucket", "test-image.png")

    mock_storage_client.bucket().blob.assert_called_once_with("generated-images/test-image.png")
    assert image_data.read() == b'mock image data'
    assert content_type == 'image/png'

def test_get_image_from_gcs_not_found(mock_storage_client, mock_blob):
    """
    Should return None when the image is not found in GCS.
    """
    mock_blob.download_as_bytes.side_effect = exceptions.NotFound("File not found")

    image_data, content_type = get_image_from_gcs("test-bucket", "not-found.png")

    assert image_data is None
    assert content_type is None