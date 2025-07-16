import os
import google.auth
import google.auth.transport.requests
import requests
from pydantic import BaseModel
from typing import List, Optional
from .utils import VertexAIError
from .gcs_utils import upload_base64_to_gcs
import uuid

LYRIA_MODEL_ID = "lyria-002"


class LyriaInstance(BaseModel):
    prompt: str
    negative_prompt: Optional[str] = None
    seed: Optional[int] = None


class LyriaParameters(BaseModel):
    sample_count: Optional[int] = None


class LyriaApiRequest(BaseModel):
    instances: List[LyriaInstance]
    parameters: Optional[LyriaParameters] = None


class LyriaPrediction(BaseModel):
    bytesBase64Encoded: str


class LyriaApiResponse(BaseModel):
    predictions: List[LyriaPrediction]


def generate_audio_lyria(
    prompt: str,
    negative_prompt: Optional[str] = None,
    seed: Optional[int] = None,
    sample_count: Optional[int] = None,
) -> tuple[str, str]:
    """
    Generates audio using the Lyria model, saves it to GCS, and returns the filename and GCS URI.
    """
    project_id = os.environ.get("GCP_PROJECT_ID")
    location = os.environ.get("GCP_LOCATION")
    bucket_name = os.environ.get("GCS_BUCKET_NAME")

    if not all([project_id, location, bucket_name]):
        raise ValueError(
            "Missing required environment variables: GCP_PROJECT_ID, GCP_LOCATION, GCS_BUCKET_NAME"
        )

    try:
        creds, _ = google.auth.default(
            scopes=["https://www.googleapis.com/auth/cloud-platform"]
        )
        auth_req = google.auth.transport.requests.Request()
        creds.refresh(auth_req)
        access_token = creds.token
    except Exception as e:
        raise VertexAIError(
            "Failed to get application default credentials for Lyria.", details=str(e)
        )

    instance = LyriaInstance(prompt=prompt, negative_prompt=negative_prompt, seed=seed)
    parameters = LyriaParameters(sample_count=sample_count) if sample_count else None

    api_request_payload = LyriaApiRequest(
        instances=[instance], parameters=parameters
    ).model_dump_json(exclude_none=True)

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    api_url = f"https://{location}-aiplatform.googleapis.com/v1/projects/{project_id}/locations/{location}/publishers/google/models/{LYRIA_MODEL_ID}:predict"

    try:
        response = requests.post(
            api_url, headers=headers, data=api_request_payload, timeout=300
        )
        response.raise_for_status()

        api_response = LyriaApiResponse.model_validate_json(response.content)

        if not api_response.predictions:
            raise VertexAIError("Lyria API returned no predictions.")

        # For simplicity, we'll take the first generated audio
        audio_base64 = api_response.predictions[0].bytesBase64Encoded
        
        filename, gcs_uri = upload_base64_to_gcs(
            bucket_name=bucket_name,
            base64_string=audio_base64,
            default_folder="generated-music",
            mime_type="audio/wav",
        )
        
        return filename, gcs_uri

    except requests.exceptions.HTTPError as http_err:
        error_details = ""
        try:
            error_content = http_err.response.json()
            error_details = error_content.get("error", {}).get("message", str(http_err))
        except ValueError:
            error_details = str(http_err.response.text)
        raise VertexAIError(
            f"Lyria API request failed with status {http_err.response.status_code}",
            details=error_details,
        )
    except Exception as e:
        raise VertexAIError(
            "An unexpected error occurred while processing the Lyria request.",
            details=str(e),
        )
