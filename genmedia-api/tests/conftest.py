import pytest
from dotenv import load_dotenv
import os

def pytest_configure(config):
    """
    Load environment variables from .env file before test collection.
    """
    dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env')
    if os.path.exists(dotenv_path):
        load_dotenv(dotenv_path=dotenv_path)
    else:
        print(f"Warning: .env file not found at {dotenv_path}")
    # Set a default project ID for testing if not already set
    if "PROJECT_ID" not in os.environ:
        os.environ["PROJECT_ID"] = "test-project"
