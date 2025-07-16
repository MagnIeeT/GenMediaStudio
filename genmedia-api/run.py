from dotenv import load_dotenv
from typing import Optional
import os
import uvicorn
from app import create_app
from fastmcp import FastMCP
from app.audio_generation import generate_audio_tts, DEFAULT_TTS_VOICE # Import new function and default
import base64
from app.image_generation import (
    generate_image_imagen,
    generate_virtual_try_on_image,
    VtonParameters,
)
from app.gcs_utils import generate_signed_url
from app.utils import VertexAIError  # For error handling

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
mcp: FastMCP = FastMCP(name="GenMediaAPI")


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
    seed: Optional[int] = None,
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
        results.append(
            {
                "image_url": f"/images/{image_filename}",
                "gcs_uri": gcs_uri,
                "signed_url": signed_url,
            }
        )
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

async def virtual_try_on_tool(
    person_image_gcs_uri: str,
    person_image_mime_type: str,  # e.g., "image/jpeg" or "image/png"
    product_image_gcs_uri: str,
    product_image_mime_type: str,  # e.g., "image/jpeg" or "image/png"
    sample_count: int = 1,
    base_steps: int = 32,
    seed: Optional[int] = None,
    safety_setting: str = "block_medium_and_above",
    person_generation: str = "allow_adult",
    add_watermark: bool = True,
):
    """
    Performs Virtual Try-On given a person image and a product image (both as GCS URIs).

    Args:
        person_image_gcs_uri: GCS URI of the person's image.
        person_image_mime_type: MIME type of the person's image (e.g., "image/png", "image/jpeg").
        product_image_gcs_uri: GCS URI of the product's image.
        product_image_mime_type: MIME type of the product's image (e.g., "image/png", "image/jpeg").
        sample_count: Number of images to generate (1-4).
        base_steps: Controls image generation quality vs. latency.
        seed: Random seed for generation.
        safety_setting: Safety filter level.
        person_generation: Controls generation of people.
        add_watermark: Whether to add a watermark.

    Returns:
        A list of dictionaries, where each dictionary contains the `gcs_uri` and `signed_url`
        for a generated VTON image.
        Returns an error dictionary if VTON fails or no images are generated.
    """
    bucket_name = os.getenv("GCS_BUCKET_NAME")
    if not bucket_name:
        # FastMCP tools should ideally raise exceptions that MCP can convert to errors
        raise ValueError("GCS_BUCKET_NAME environment variable not set")

    vton_params = VtonParameters(
        sampleCount=sample_count,
        baseSteps=base_steps,
        seed=seed,
        safetySetting=safety_setting,
        personGeneration=person_generation,
        addWatermark=add_watermark,
    )

    try:
        # Since generate_virtual_try_on_image is async, we need to await it.
        # If the tool itself cannot be async for FastMCP, we'd need to run this
        # in an event loop. Assuming FastMCP can handle async tool functions.
        generated_gcs_uris = await generate_virtual_try_on_image(
            person_image_gcs_uri=person_image_gcs_uri,
            person_image_mime_type=person_image_mime_type,
            product_image_gcs_uri=product_image_gcs_uri,
            product_image_mime_type=product_image_mime_type,
            params=vton_params,
        )
    except VertexAIError as e:
        # Log the error or handle it as needed for MCP
        print(f"VTON Tool Error (VertexAIError): {e.details}")
        return {"error": "VTON generation failed.", "details": e.details}
    except ValueError as e:  # Catch other validation errors
        print(f"VTON Tool Error (ValueError): {str(e)}")
        return {"error": "VTON input validation failed.", "details": str(e)}
    except Exception as e:  # Catch any other unexpected errors
        print(f"VTON Tool Error (Exception): {str(e)}")
        return {"error": "An unexpected error occurred during VTON.", "details": str(e)}

    results = []
    if generated_gcs_uris:
        for gcs_uri in generated_gcs_uris:
            blob_name = gcs_uri.replace(f"gs://{bucket_name}/", "")
            try:
                signed_url = generate_signed_url(bucket_name, blob_name)
                results.append({"gcs_uri": gcs_uri, "signed_url": signed_url})
            except Exception as e:
                print(f"Error generating signed URL for {gcs_uri}: {str(e)}")
                results.append(
                    {
                        "gcs_uri": gcs_uri,
                        "signed_url": None,  # Indicate signed URL generation failure
                        "error": f"Failed to generate signed URL: {str(e)}",
                    }
                )

    if not results:
        return {
            "error": "VTON processing returned no images or failed to get signed URLs."
        }

    return {"generated_vton_images": results}

# 3. Register tools with the MCP server
mcp.tool(generate_image_tool, name="generate_image")
mcp.tool(get_image_tool, name="get_image_url")
# mcp.tool(generate_audio_tool, name="generate_audio") # This was commented out in original
# mcp.tool(get_audio_tool, name="get_audio_url") # This was commented out in original

# Register the new VTON tool
# If virtual_try_on_tool is async, FastMCP needs to support it.
# If not, we might need `asyncio.run(virtual_try_on_tool(...))` if called from sync context,
# but tool registration itself should be fine.
mcp.tool(virtual_try_on_tool, name="virtual_try_on")


# 4. Create the MCP sub-application
mcp_app = mcp.http_app(path="/mcp", stateless_http=True)

# 5. Mount the MCP server as a sub-application
app.mount("/mcp-server", mcp_app)


# 6. Set the lifespan context for the main app
app.router.lifespan_context = mcp_app.lifespan

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5001))
    uvicorn.run(app, host="0.0.0.0", port=port)
