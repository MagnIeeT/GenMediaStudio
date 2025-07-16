import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app import create_app
from app.routers.video_generation import router
from app.video_generation import VideoGenerationJob, PaginatedVideoJobsResponse

app = create_app()
app.include_router(router)
client = TestClient(app)


@pytest.fixture
def mock_video_generation_service():
    with patch("app.routers.video_generation.vg") as mock_service:
        yield mock_service


def test_create_video_generation_route_success(mock_video_generation_service):
    # Arrange
    mock_video_generation_service.generate_video.return_value = VideoGenerationJob(
        id="123",
        prompt="test prompt",
        output_gcs_bucket="test-bucket",
    )

    # Act
    response = client.post(
        "/video-generation/team/test-team",
        json={"prompt": "test prompt"},
    )

    # Assert
    assert response.status_code == 200
    assert response.json()["id"] == "123"


def test_get_all_video_jobs_route_success(mock_video_generation_service):
    # Arrange
    mock_video_generation_service.get_all_video_jobs.return_value = (
        PaginatedVideoJobsResponse(
            jobs=[],
            next_page_token=None,
        )
    )

    # Act
    response = client.get("/video-generation/team/test-team")

    # Assert
    assert response.status_code == 200
    assert response.json() == {"jobs": [], "next_page_token": None}


def test_get_video_job_route_success(mock_video_generation_service):
    # Arrange
    mock_video_generation_service.check_and_update_job_status.return_value = (
        VideoGenerationJob(
            id="123",
            prompt="test prompt",
            output_gcs_bucket="test-bucket",
        )
    )

    # Act
    response = client.get("/video-generation/123/team/test-team")

    # Assert
    assert response.status_code == 200
    assert response.json()["id"] == "123"
