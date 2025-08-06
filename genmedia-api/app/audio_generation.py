import mimetypes
import os
import re
import struct
import uuid

from google import genai
from google.genai import types
from google.api_core import exceptions as google_exceptions
from google.cloud import secretmanager

from .gcs_utils import upload_to_gcs
from .utils import VertexAIError

DEFAULT_TTS_VOICE = "Zephyr"


def _save_temp_binary_file(file_name: str, data: bytes):
    """Saves binary data to a local temporary file."""
    temp_dir = "/tmp"
    if not os.path.exists(temp_dir):
        os.makedirs(temp_dir, exist_ok=True)

    path = os.path.join(temp_dir, file_name)
    with open(path, "wb") as f:
        f.write(data)
    print(f"Temporary file saved to: {path}")
    return path


def parse_audio_mime_type(mime_type: str) -> dict[str, int | None]:
    """
    Parses bits per sample and rate from an audio MIME type string.
    Assumes bits per sample is encoded like "L16" and rate as "rate=xxxxx".
    Args:
        mime_type: The audio MIME type string (e.g., "audio/L16;rate=24000").
    Returns:
        A dictionary with "bits_per_sample" and "rate" keys. Values will be
        integers if found, otherwise None.
    """
    bits_per_sample = 16
    rate = 24000

    parts = mime_type.split(";")
    for param in parts:
        param = param.strip()
        if param.lower().startswith("rate="):
            try:
                rate_str = param.split("=", 1)[1]
                rate = int(rate_str)
            except (ValueError, IndexError):
                pass
        elif re.match(r"audio/L\d+", param, re.IGNORECASE):
            try:
                bits_str = param.split("L", 1)[1]
                bits_per_sample = int(bits_str)
            except (ValueError, IndexError):
                pass

    return {"bits_per_sample": bits_per_sample, "rate": rate}


# From AI Studio's sample code
def convert_to_wav(audio_data: bytes, mime_type: str) -> bytes:
    """
    Generates a WAV file header for the given audio data and parameters.
    Args:
        audio_data: The raw audio data as a bytes object.
        mime_type: Mime type of the audio data.
    Returns:
        A bytes object representing the WAV file with a proper header.
    """
    parameters = parse_audio_mime_type(mime_type)
    bits_per_sample = parameters.get("bits_per_sample", 16)
    sample_rate = parameters.get("rate", 24000)
    num_channels = 1

    data_size = len(audio_data)
    bytes_per_sample = bits_per_sample // 8
    block_align = num_channels * bytes_per_sample
    byte_rate = sample_rate * block_align

    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF",  # ChunkID
        36 + data_size,  # ChunkSize (total file size - 8 bytes for RIFF and ChunkSize)
        b"WAVE",  # Format
        b"fmt ",  # Subchunk1ID (Format chunk)
        16,  # Subchunk1Size (16 for PCM)
        1,  # AudioFormat (1 for PCM)
        num_channels,  # NumChannels
        sample_rate,  # SampleRate
        byte_rate,  # ByteRate
        block_align,  # BlockAlign
        bits_per_sample,  # BitsPerSample
        b"data",  # Subchunk2ID (Data chunk)
        data_size,  # Subchunk2Size (size of actual audio data)
    )
    return header + audio_data


def generate_audio_tts(
    text_to_speak: str,
    style: str,
    bucket_name: str,
    voice_name: str = DEFAULT_TTS_VOICE,
):
    """
    Generates audio from text using a TTS model and uploads to GCS.
    """
    project_id = os.environ.get("GCP_PROJECT_ID")
    secret_client = secretmanager.SecretManagerServiceClient()
    secret_name = f"projects/{project_id}/secrets/gemini-api-key/versions/latest"
    response = secret_client.access_secret_version(name=secret_name)
    api_key = response.payload.data.decode("UTF-8")

    if not api_key:
        raise ValueError("GEMINI_API_KEY secret not found in Secret Manager.")

    prompt_text = f'Read the following text in {style}: "{text_to_speak}"'

    try:
        client = genai.Client(api_key=api_key)

        tts_model = "gemini-2.5-flash-preview-tts"
        contents = [
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=prompt_text)],
            ),
        ]

        generate_content_config = types.GenerateContentConfig(
            response_modalities=["audio"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(
                        voice_name=voice_name
                    )
                )
            ),
        )

        audio_chunks = []
        audio_mime_type = "audio/L16;rate=24000"

        for chunk in client.models.generate_content_stream(
            model=tts_model,
            contents=contents,
            config=generate_content_config,
        ):
            if (
                chunk.candidates
                and chunk.candidates[0].content
                and chunk.candidates[0].content.parts
                and chunk.candidates[0].content.parts[0].inline_data
                and chunk.candidates[0].content.parts[0].inline_data.data
            ):
                inline_data_part = chunk.candidates[0].content.parts[0].inline_data
                audio_chunks.append(inline_data_part.data)
                if (
                    audio_mime_type == "audio/L16;rate=24000"
                    and inline_data_part.mime_type
                ):
                    audio_mime_type = inline_data_part.mime_type
            elif chunk.text:
                print(f"TTS Model Text Output: {chunk.text}")

        if not audio_chunks:
            raise VertexAIError(
                "No audio data received from TTS model.",
                details="The model did not return any audio chunks.",
            )

        full_audio_data = b"".join(audio_chunks)

        file_extension = mimetypes.guess_extension(audio_mime_type)
        final_audio_data = full_audio_data

        if file_extension is None or "L16" in audio_mime_type.upper():
            file_extension = ".wav"
            final_audio_data = convert_to_wav(full_audio_data, audio_mime_type)
        elif not file_extension.startswith("."):
            file_extension = "." + file_extension

        unique_filename_stem = str(uuid.uuid4())
        local_temp_filename = f"{unique_filename_stem}{file_extension}"

        temp_file_path = _save_temp_binary_file(local_temp_filename, final_audio_data)

        gcs_blob_name = f"generated-audio/{local_temp_filename}"
        try:
            _, gcs_uri = upload_to_gcs(bucket_name, temp_file_path, gcs_blob_name)
            return os.path.basename(local_temp_filename), gcs_uri
        finally:
            os.remove(temp_file_path)

        return os.path.basename(local_temp_filename), gcs_uri

    except google_exceptions.GoogleAPICallError as e:
        raise VertexAIError("TTS API Call Error", details=str(e))
    except Exception as e:
        raise VertexAIError(f"TTS generation failed: {str(e)}", details=str(e))
