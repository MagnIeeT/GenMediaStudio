
from dotenv import load_dotenv
import os
import uvicorn
from app import create_app
from fastmcp import FastMCP
from app.image_generation import generate_image_imagen
from app.gcs_utils import get_image_from_gcs
import base64

# Load environment variables from .env file
load_dotenv()

# --- Debugging Step ---
# Print the environment variables to verify they are loaded.
print("--- Loading environment variables ---")
project_id = os.getenv("GCP_PROJECT_ID")
location = os.getenv("GCP_LOCATION")
bucket_name = os.getenv("GCS_BUCKET_NAME")

print(f"PROJECT_ID: {project_id}")
print(f"LOCATION: {location}")
print(f"GCS_BUCKET_NAME: {bucket_name}")
print("------------------------------------")
# --- End Debugging Step ---

# 1. Create the main FastAPI app
app = create_app()

# 2. Create the FastMCP server
mcp = FastMCP(name="GenMediaAPI", stateless_http=True)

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
    Generates one or more images based on a detailed text prompt using Google's Imagen models and uploads them to a GCS bucket.

    This tool is ideal for creating high-quality images from textual descriptions.
    It supports various customization options, including aspect ratio, negative prompts, and safety filters.

    The GCS bucket name is automatically retrieved from the `GCS_BUCKET_NAME` environment variable.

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
        A list of dictionaries, where each dictionary contains the proxied `image_url` and the direct `gcs_uri` for a generated image.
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
        results.append({
            "image_url": f"/images/{image_filename}",
            "gcs_uri": gcs_uri
        })
    return results

def get_image_tool(filename: str):
    """
    Retrieves a specific image from Google Cloud Storage and returns it as a base64 encoded string.

    This tool is useful for fetching previously generated images for display or further processing.
    The GCS bucket name is automatically retrieved from the `GCS_BUCKET_NAME` environment variable.

    Args:
        filename: The name of the image file to retrieve (e.g., 'my-image.png').

    Returns:
        A dictionary containing the base64 encoded image data and its MIME type.
        Returns an error dictionary if the image is not found.
    """
    bucket_name = os.getenv("GCS_BUCKET_NAME")
    if not bucket_name:
        raise ValueError("GCS_BUCKET_NAME environment variable not set")
    
    image_data_io, mimetype = get_image_from_gcs(bucket_name, filename)
    if image_data_io:
        encoded_image = base64.b64encode(image_data_io.getvalue()).decode('utf-8')
        return {"image_data": encoded_image, "mimetype": mimetype}
    return {"error": "Image not found"}

# 3. Register tools with the MCP server
mcp.tool(generate_image_tool, name="generate_image")
mcp.tool(get_image_tool, name="get_image")

# 4. Create the MCP sub-application
mcp_app = mcp.http_app(path='/mcp')

# 5. Mount the MCP server as a sub-application
app.mount("/mcp-server", mcp_app)

# 6. Set the lifespan context for the main app
app.router.lifespan_context = mcp_app.lifespan

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5001))
    uvicorn.run(app, host="0.0.0.0", port=port)
