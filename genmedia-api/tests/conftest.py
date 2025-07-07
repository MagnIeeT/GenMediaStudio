import pytest
from dotenv import load_dotenv
import os
from unittest.mock import patch, MagicMock

def pytest_configure(config):
    """
    Load environment variables from .env file before test collection.
    """
    # Set dummy environment variables for the entire test run
    # This ensures they are available when modules are imported.
    os.environ["GCP_PROJECT_ID"] = "test-project"
    os.environ["GCS_BUCKET_NAME"] = "test-bucket"
    os.environ["GCP_LOCATION"] = "test-location"
    os.environ["SIGNING_SERVICE_ACCOUNT_EMAIL"] = "test-sa@example.com"
    os.environ["CI"] = "true"

    dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env')
    if os.path.exists(dotenv_path):
        load_dotenv(dotenv_path=dotenv_path)
    else:
        print(f"Warning: .env file not found at {dotenv_path}")

@pytest.fixture(autouse=True)
def mock_google_auth():
    """
    Automatically mock google.auth.default() for all tests to prevent
    actual credential lookups during test collection and execution.
    """
    mock_credentials = MagicMock()
    mock_credentials.service_account_email = "test-sa@example.com"
    
    with patch('google.auth.default', return_value=(mock_credentials, 'test-project')) as mock_auth:
        yield mock_auth
