import pytest
from dotenv import load_dotenv
import os
from unittest.mock import patch, MagicMock

def pytest_configure(config):
    """
    Load environment variables and mock authentication before test collection.
    """
    # Set dummy environment variables for the entire test run
    os.environ["GCP_PROJECT_ID"] = "test-project"
    os.environ["GCS_BUCKET_NAME"] = "test-bucket"
    os.environ["GCP_LOCATION"] = "test-location"
    os.environ["SIGNING_SERVICE_ACCOUNT_EMAIL"] = "test-sa@example.com"
    os.environ["CI"] = "true"

    # Mock google.auth.default() for the entire test session
    mock_credentials = MagicMock()
    mock_credentials.service_account_email = "test-sa@example.com"
    
    patcher = patch('google.auth.default', return_value=(mock_credentials, 'test-project'))
    patcher.start()
    
    # Register a cleanup function to stop the patcher
    config.add_cleanup(patcher.stop)

    # Load .env file if it exists
    dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env')
    if os.path.exists(dotenv_path):
        load_dotenv(dotenv_path=dotenv_path)
    else:
        print(f"Warning: .env file not found at {dotenv_path}")
