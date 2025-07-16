import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app import create_app

# A sample 1x1 transparent PNG for testing base64 uploads
SAMPLE_B64_PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="


@pytest.fixture(scope="module")
def client():
    """Create a test client for the app."""
    app = create_app()
    with TestClient(app) as c:
        yield c


# --- Test Photoshoot Endpoints ---



