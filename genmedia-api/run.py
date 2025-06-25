from dotenv import load_dotenv
import os
import uvicorn
from app import create_app
from fastmcp import FastMCP
from app.image_generation import generate_image_imagen
from app.audio_generation import generate_audio_tts, DEFAULT_TTS_VOICE # Import new function and default
from app.gcs_utils import get_image_from_gcs, generate_signed_url
import base64

# Load environment variables from .env file
load_dotenv()

# --- Debugging Step ---
# Print the environment variables to verify they are loaded.
print("--- Loading environment variables ---")
project_id = os.getenv("GCP_PROJECT_ID")
location = os.getenv("GCP_LOCATION")
bucket_name = os.getenv("GCS_BUCKET_NAME")
gemini_api_key = os.getenv("GEMINI_API_KEY")

print(f"PROJECT_ID: {project_id}")
print(f"LOCATION: {location}")
print(f"GCS_BUCKET_NAME: {bucket_name}")
print(f"GEMINI_API_KEY: {'Exists' if gemini_api_key else 'NOT SET'}")
print("------------------------------------")
# --- End Debugging Step ---

# 1. Create the main FastAPI app
app = create_app()

# 2. Create the FastMCP server
mcp = FastMCP(name="GenMediaAPI")

# --- Tool Wrappers ---
def generate_image_tool(
    prompt: str,
    model: str = "imagen4",
    number_of_images: int = 1,
    aspect_ratio: str = "1:1",
    negative_prompt: str = "",
    person_generation: str = "allow_adult",
    safety_filter_level: str = "block_medium_and_above",
    add_watermark: bool = True,
    output_mime_type: str = "image/png",
    seed: int = None,
):
    """
    Generates one or more images and returns a temporary signed URL for each.

    This is the primary tool for creating new images. It returns a temporary, secure URL (`signed_url`)
    that can be used directly to display or download the image. This URL is recommended for most use cases.

    Args:
        prompt: The detailed text description of the image to generate.
        model: The specific Imagen model to use. Supported models are 'imagen4', 'imagen4-ultra', and 'imagen-fast'.
        number_of_images: The number of images to generate (1-4).
        aspect_ratio: The desired aspect ratio of the image (e.g., "1:1", "16:9").
        negative_prompt: A description of what to avoid in the image.
        person_generation: Specifies how to handle the generation of people in images.
        safety_filter_level: The level of safety filtering to apply.
        add_watermark: Whether to add a Google watermark to the image.
        output_mime_type: The desired MIME type of the output image ('image/png' or 'image/jpeg').
        seed: A random seed for reproducible image generation.

    Returns:
        A list of dictionaries, where each dictionary contains the `signed_url` (a temporary, direct link to the image),
        the `image_url` (an API endpoint to refresh the signed URL), and the `gcs_uri` (the permanent GCS path).
    """
    bucket_name = os.getenv("GCS_BUCKET_NAME")
    if not bucket_name:
        raise ValueError("GCS_BUCKET_NAME environment variable not set")
    
    image_data_list = generate_image_imagen(
        prompt=prompt,
        bucket_name=bucket_name,
        model=model,
        number_of_images=number_of_images,
        aspect_ratio=aspect_ratio,
        negative_prompt=negative_prompt,
        person_generation=person_generation,
        safety_filter_level=safety_filter_level,
        add_watermark=add_watermark,
        output_mime_type=output_mime_type,
        seed=seed,
    )

    results = []
    for image_filename, gcs_uri in image_data_list:
        blob_name = f"generated-images/{image_filename}"
        signed_url = generate_signed_url(bucket_name, blob_name)
        results.append({
            "image_url": f"/images/{image_filename}",
            "gcs_uri": gcs_uri,
            "signed_url": signed_url
        })
    return results

def get_image_tool(filename: str):
    """
    Generates a new, temporary signed URL for an existing image file.

    Use this tool when you have the filename of an image and need a fresh, temporary URL to access it.
    This is useful if a previous signed URL has expired.

    Args:
        filename: The name of the image file to retrieve (e.g., 'my-image.png').

    Returns:
        A dictionary containing the new `signed_url`.
        Returns an error dictionary if the image is not found.
    """
    bucket_name = os.getenv("GCS_BUCKET_NAME")
    if not bucket_name:
        raise ValueError("GCS_BUCKET_NAME environment variable not set")
    
    blob_name = f"generated-images/{filename}"
    signed_url = generate_signed_url(bucket_name, blob_name)
    if signed_url:
        return {"signed_url": signed_url}
    return {"error": "Image not found or failed to generate signed URL"}

def generate_audio_tool(text: str, style: str, voice_name: str = DEFAULT_TTS_VOICE):
    """
    Generates audio from text with a specified style and voice.

    Args:
        text: The text to be converted to speech.
        style: The speaking style (e.g., "dramatic whisper", "energetic announcement").
        voice_name: The name of the prebuilt voice to use (e.g., "Zephyr").

    Returns:
        A dictionary containing the `signed_url` (a temporary, direct link to the audio),
        the `audio_url` (an API endpoint to refresh the signed URL), and the `gcs_uri` (the permanent GCS path).
    """
    bucket_name = os.getenv("GCS_BUCKET_NAME")
    if not bucket_name:
        raise ValueError("GCS_BUCKET_NAME environment variable not set")
    
    if not os.getenv("GEMINI_API_KEY"):
        raise ValueError("GEMINI_API_KEY environment variable not set for TTS tool.")

    audio_filename, gcs_uri = generate_audio_tts(
        text_to_speak=text,
        style=style,
        bucket_name=bucket_name,
        voice_name=voice_name
    )
    
    blob_name = f"generated-audio/{audio_filename}"
    signed_url = generate_signed_url(bucket_name, blob_name)
    
    return {
        "audio_url": f"/audio/{audio_filename}",
        "gcs_uri": gcs_uri,
        "signed_url": signed_url
    }

def get_audio_tool(filename: str):
    """
    Generates a new, temporary signed URL for an existing audio file.

    Args:
        filename: The name of the audio file to retrieve (e.g., 'my-speech.wav').

    Returns:
        A dictionary containing the new `signed_url`.
        Returns an error dictionary if the audio file is not found.
    """
    bucket_name = os.getenv("GCS_BUCKET_NAME")
    if not bucket_name:
        raise ValueError("GCS_BUCKET_NAME environment variable not set")
    
    blob_name = f"generated-audio/{filename}"
    signed_url = generate_signed_url(bucket_name, blob_name)
    if signed_url:
        return {"signed_url": signed_url}
    return {"error": "Audio file not found or failed to generate signed URL"}

# 3. Register tools with the MCP server
mcp.tool(generate_image_tool, name="generate_image")
mcp.tool(get_image_tool, name="get_image_url")
# mcp.tool(generate_audio_tool, name="generate_audio") # This was commented out in original
# mcp.tool(get_audio_tool, name="get_audio_url") # This was commented out in original


# 4. Create the MCP sub-application
mcp_app = mcp.http_app(path='/mcp', stateless_http=True)

# 5. Mount the MCP server as a sub-application
app.mount("/mcp-server", mcp_app)


# 6. Set the lifespan context for the main app
app.router.lifespan_context = mcp_app.lifespan

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5001))
    uvicorn.run(app, host="0.0.0.0", port=port)
