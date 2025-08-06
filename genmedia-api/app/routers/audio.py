from fastapi import APIRouter, HTTPException
import os
from typing import Optional, List
from pydantic import BaseModel
from ..gcs_utils import generate_public_url, upload_base64_to_gcs, SignedUrlError
from ..audio_generation import generate_audio_tts, DEFAULT_TTS_VOICE
from ..utils import VertexAIError
from .. import audio_generation_service as ags
import uuid

router = APIRouter()

AUDIO_GENERATED_FOLDER = "audio-generated"


class GenerateAudioRequest(BaseModel):
    prompt: str
    negative_prompt: Optional[str] = None
    seed: int = 1
    sample_count: int = 1


class AudioResponse(BaseModel):
    gcs_uri: str
    signed_url: str


class GenerateTtsAudioRequest(BaseModel):
    text: str
    style: str
    voice_name: str = DEFAULT_TTS_VOICE


@router.post("/generate-tts-audio")
def generate_audio_route(request: GenerateTtsAudioRequest):
    bucket_name = os.environ.get("GCS_BUCKET_NAME")
    if not bucket_name:
        raise HTTPException(status_code=500, detail="GCS_BUCKET_NAME not set")

    try:
        audio_filename, gcs_uri = generate_audio_tts(
            text_to_speak=request.text,
            style=request.style,
            bucket_name=bucket_name,
            voice_name=request.voice_name,
        )

        blob_name = f"generated-audio/{audio_filename}"
        # Per requirements, returning a public URL instead of a signed URL.
        # The GCS bucket must be publicly accessible for this to work.
        public_url = f"https://storage.googleapis.com/{bucket_name}/{blob_name}"

        return {
            "audio_url": f"/audio/{audio_filename}",
            "gcs_uri": gcs_uri,
            "signed_url": public_url,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except VertexAIError as e:
        raise HTTPException(
            status_code=500, detail=e.details if hasattr(e, "details") else str(e)
        )
    except SignedUrlError as e:
        raise HTTPException(
            status_code=500, detail={"message": str(e), "details": e.details}
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to generate audio: {str(e)}"
        )


@router.get("/audio/{filename}")
def get_audio(filename: str):
    """Returns a new signed URL for an existing audio file in the GCS bucket."""
    bucket_name = os.environ.get("GCS_BUCKET_NAME")
    if not bucket_name:
        raise HTTPException(status_code=500, detail="GCS_BUCKET_NAME not configured")

    blob_name = f"generated-audio/{filename}"

    try:
        signed_url = generate_public_url(bucket_name, blob_name)
        if signed_url:
            return {"signed_url": signed_url}
    except SignedUrlError as e:
        if "not found" in str(e).lower():
            raise HTTPException(status_code=404, detail=str(e))
        raise HTTPException(
            status_code=500, detail={"message": str(e), "details": e.details}
        )


@router.post("/audio-generation", response_model=List[AudioResponse])
def audio_generation_route(request: GenerateAudioRequest):
    """
    Generate audio using the Lyria model.
    """
    bucket_name = os.environ.get("GCS_BUCKET_NAME")
    if not bucket_name:
        raise HTTPException(status_code=500, detail="GCS_BUCKET_NAME not configured")

    try:
        audio_data_list = ags.generate_audio_lyria(
            prompt=request.prompt,
            negative_prompt=request.negative_prompt,
            seed=request.seed,
            sample_count=request.sample_count,
        )

        results = []
        for i, audio_base64 in enumerate(audio_data_list):
            _, gcs_uri = upload_base64_to_gcs(
                bucket_name=bucket_name,
                base64_string=audio_base64,
                desired_blob_name=f"{AUDIO_GENERATED_FOLDER}/{uuid.uuid4()}.wav",
                default_folder=AUDIO_GENERATED_FOLDER,
                mime_type="audio/wav",
            )
            blob_name = gcs_uri.replace(f"gs://{bucket_name}/", "")
            signed_url = generate_public_url(bucket_name, blob_name)
            results.append(AudioResponse(gcs_uri=gcs_uri, signed_url=signed_url))

        return results

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except (VertexAIError, SignedUrlError) as e:
        raise HTTPException(
            status_code=500, detail=e.details if hasattr(e, "details") else str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"An unexpected error occurred: {str(e)}"
        )
