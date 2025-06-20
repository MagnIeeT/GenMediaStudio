import mimetypes
import os
from google import genai
from google.genai import types
from PIL import Image
from io import BytesIO
import uuid
from google.api_core import exceptions
from .utils import VertexAIError
from .gcs_utils import upload_to_gcs

def save_binary_file(file_name, data):
    """Saves binary data to a local file."""
    with open(file_name, "wb") as f:
        f.write(data)
    print(f"File saved to: {file_name}")


def generate_image_flash(prompt: str, bucket_name: str):
    """Generates an image using the flash model and uploads to GCS."""
    project_id = os.environ.get("PROJECT_ID")
    location = os.environ.get("LOCATION")
    client = genai.Client(vertexai=True, project=project_id, location=location)
    
    model = "gemini-2.0-flash-preview-image-generation"
    contents = [types.Content(role="user", parts=[types.Part.from_text(text=prompt)])]
    generate_content_config = types.GenerateContentConfig(
        response_modalities=["IMAGE", "TEXT"],
    )
    try:
        for chunk in client.models.generate_content_stream(
            model=model,
            contents=contents,
            config=generate_content_config,
        ):
            if (
                chunk.candidates and chunk.candidates[0].content and chunk.candidates[0].content.parts
                and chunk.candidates[0].content.parts[0].inline_data and chunk.candidates[0].content.parts[0].inline_data.data
            ):
                inline_data = chunk.candidates[0].content.parts[0].inline_data
                data_buffer = inline_data.data
                file_extension = mimetypes.guess_extension(inline_data.mime_type) or ".png"
                
                # Use the /tmp directory for the local file
                local_file_name = f"/tmp/{uuid.uuid4()}{file_extension}"
                save_binary_file(local_file_name, data_buffer)
                
                gcs_blob_name = f"generated-images/{os.path.basename(local_file_name)}"
                image_filename, gcs_uri = upload_to_gcs(bucket_name, local_file_name, gcs_blob_name)
                
                os.remove(local_file_name) # Clean up local file
                return image_filename, gcs_uri
    except exceptions.GoogleAPICallError as e:
        raise VertexAIError("Vertex AI API Error", details=e.message)
    return None, None

IMAGEN_MODELS = {
    "imagen4": "imagen-4.0-generate-preview-06-06",
    "imagen4-ultra": "imagen-4.0-ultra-generate-preview-06-06",
    "imagen-fast": "imagen-4.0-fast-generate-preview-06-06",
}

SUPPORTED_ASPECT_RATIOS = ["1:1", "3:4", "4:3", "9:16", "16:9"]
MAX_PROMPT_TOKENS = 480
SUPPORTED_SAFETY_FILTER_LEVELS = ["block_low_and_above", "block_medium_and_above", "block_only_high", "block_none"]
SUPPORTED_PERSON_GENERATION = ["dont_allow", "allow_adult", "allow_all"]
SUPPORTED_MIME_TYPES = ["image/png", "image/jpeg"]
MAX_IMAGES_PER_REQUEST = 4

def generate_image_imagen(
    prompt: str,
    bucket_name: str,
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
    """Generates an image using the imagen model and uploads to GCS."""
    if number_of_images > MAX_IMAGES_PER_REQUEST:
        raise ValueError(f"Number of images cannot exceed {MAX_IMAGES_PER_REQUEST}.")
    if seed is not None and add_watermark:
        raise ValueError("The 'seed' parameter cannot be used when 'add_watermark' is set to true.")
    if aspect_ratio not in SUPPORTED_ASPECT_RATIOS:
        raise ValueError(f"Invalid aspect ratio: {aspect_ratio}. Supported ratios are: {SUPPORTED_ASPECT_RATIOS}")
    if safety_filter_level not in SUPPORTED_SAFETY_FILTER_LEVELS:
        raise ValueError(f"Invalid safety_filter_level: {safety_filter_level}. Supported values are: {SUPPORTED_SAFETY_FILTER_LEVELS}")
    if person_generation not in SUPPORTED_PERSON_GENERATION:
        raise ValueError(f"Invalid person_generation: {person_generation}. Supported values are: {SUPPORTED_PERSON_GENERATION}")
    if output_mime_type not in SUPPORTED_MIME_TYPES:
        raise ValueError(f"Invalid output_mime_type: {output_mime_type}. Supported values are: {SUPPORTED_MIME_TYPES}")

    project_id = os.environ.get("PROJECT_ID")
    location = os.environ.get("LOCATION")

    # Use a separate client with a global endpoint for token counting
    token_client = genai.Client(vertexai=True, project=project_id, location="global")
    try:
        token_count_response = token_client.models.count_tokens(
            model='gemini-2.5-flash',
            contents=[prompt]
        )
        if token_count_response.total_tokens > MAX_PROMPT_TOKENS:
            raise ValueError(f"Prompt is too long. Maximum token count is {MAX_PROMPT_TOKENS}, but got {token_count_response.total_tokens}.")
    except exceptions.GoogleAPICallError as e:
        raise VertexAIError("Vertex AI API Error during token counting", details=e.message)

    # Use the regional client for image generation
    client = genai.Client(vertexai=True, project=project_id, location=location)

    actual_model_name = IMAGEN_MODELS[model]

    try:
        result = client.models.generate_images(
            model=actual_model_name,
            prompt=prompt,
            config=dict(
                number_of_images=number_of_images,
                output_mime_type=output_mime_type,
                person_generation=person_generation,
                aspect_ratio=aspect_ratio,
                add_watermark=add_watermark,
                safety_filter_level=safety_filter_level,
                negative_prompt=negative_prompt,
                seed=seed,
            ),
        )
    except exceptions.GoogleAPICallError as e:
        raise VertexAIError("Vertex AI API Error during image generation", details=e.message)

    if result.generated_images:
        results = []
        for generated_image in result.generated_images:
            image = Image.open(BytesIO(generated_image.image.image_bytes))
            
            file_extension = mimetypes.guess_extension(output_mime_type) or ".png"
            # Use the /tmp directory for the local file
            local_file_name = f"/tmp/{uuid.uuid4()}{file_extension}"
            image.save(local_file_name)
            
            gcs_blob_name = f"generated-images/{os.path.basename(local_file_name)}"
            image_filename, gcs_uri = upload_to_gcs(bucket_name, local_file_name, gcs_blob_name)
            
            os.remove(local_file_name) # Clean up local file
            results.append((image_filename, gcs_uri))
        return results
    return []
