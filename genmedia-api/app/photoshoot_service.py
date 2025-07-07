import os
import base64
from google import genai
from google.genai import types
from google.api_core import exceptions
from .utils import VertexAIError # Assuming VertexAIError is a custom error class in utils

# Configure the Gemini client
# This should ideally be done once when the application starts,
# but for a service module, it can be configured here or passed around.

def generate_product_background_prompt(
    image_bytes: bytes,
    mime_type: str,
    gemini_model_name: str = "gemini-1.5-flash" # Using 1.5-flash which is more stable
) -> str:
    """
    Generates a descriptive background prompt for a product image using Gemini.

    Args:
        image_bytes: The product image in bytes.
        mime_type: The MIME type of the image (e.g., "image/jpeg", "image/png").
        gemini_model_name: The name of the Gemini model to use.

    Returns:
        A string containing the suggested background prompt.

    Raises:
        VertexAIError: If there's an issue with the Gemini API call.
        ValueError: If image_bytes is empty or mime_type is not provided.
    """
    if not image_bytes:
        raise ValueError("Image bytes cannot be empty.")
    if not mime_type:
        raise ValueError("MIME type must be provided for the image.")

    try:
        # Configure Gemini for Vertex AI using correct API
        project_id = os.environ.get("GCP_PROJECT_ID")
        location = os.environ.get("GCP_LOCATION", "global")
        if not project_id:
            raise VertexAIError("GCP_PROJECT_ID must be set for Gemini.", details="Missing environment variables")

        # Create client using the correct API structure
        client = genai.Client(
            vertexai=True,
            project=project_id,
            location=location,
        )

        # Meta-prompt to guide Gemini
        prompt_instructions = """You are an expert creative assistant for product photography.
Describe a detailed and creative background prompt for the provided product image.
This prompt will be used by an advanced image generation model (like Imagen 3) to create a new scene with the product.
Focus on suggesting elements for the background that would enhance the product's appeal.
Consider:
- Setting: (e.g., a rustic wooden table, a minimalist studio, a vibrant outdoor scene, a thematic environment like a kitchen for a food product)
- Lighting: (e.g., soft natural light, dramatic studio lighting, warm ambient light, golden hour)
- Composition: (e.g., rule of thirds, leading lines, negative space, depth of field, flat lay, dynamic angle)
- Props and Styling: (e.g., complementary props, textures, colors, lifestyle elements that tell a story)
- Overall Mood/Atmosphere: (e.g., luxurious, cozy, energetic, serene, futuristic, vintage)

Do NOT describe the product itself. Assume the product will be a separate input to the image generation model.
The output should be a single, coherent paragraph that can be directly used as a text prompt for image generation.
Be specific and imaginative. For example, instead of "a nice background", suggest "A sun-drenched wooden pier overlooking a calm turquoise ocean, with a slightly out-of-focus sailboat in the distant background. Shot during the golden hour with long, soft shadows."
"""

        # Create image part from bytes using the correct method
        image_part = types.Part.from_bytes(
            data=image_bytes,
            mime_type=mime_type
        )
        
        contents = [
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=prompt_instructions),
                    image_part
                ]
            )
        ]

        # Generate content configuration
        generate_content_config = types.GenerateContentConfig(
            temperature=0.7,  # Slightly creative but controlled
            top_p=0.9,
            max_output_tokens=4096,  # Increased to avoid MAX_TOKENS cutoff
            safety_settings=[
                types.SafetySetting(
                    category="HARM_CATEGORY_HATE_SPEECH",
                    threshold="BLOCK_MEDIUM_AND_ABOVE"
                ),
                types.SafetySetting(
                    category="HARM_CATEGORY_DANGEROUS_CONTENT",
                    threshold="BLOCK_MEDIUM_AND_ABOVE"
                ),
                types.SafetySetting(
                    category="HARM_CATEGORY_SEXUALLY_EXPLICIT",
                    threshold="BLOCK_MEDIUM_AND_ABOVE"
                ),
                types.SafetySetting(
                    category="HARM_CATEGORY_HARASSMENT",
                    threshold="BLOCK_MEDIUM_AND_ABOVE"
                )
            ]
        )

        # Call the API using the correct method
        response = client.models.generate_content(
            model=gemini_model_name,
            contents=contents,
            config=generate_content_config
        )

        # Extract the response text directly
        if response and hasattr(response, 'candidates') and response.candidates:
            candidate = response.candidates[0]
            if hasattr(candidate, 'content') and candidate.content and hasattr(candidate.content, 'parts'):
                full_text = "".join(part.text for part in candidate.content.parts if hasattr(part, 'text') and part.text)
                return full_text.strip()
        
        # If no content found
        raise VertexAIError("Gemini returned no valid content for the prompt.", details=str(response))

    except exceptions.GoogleAPICallError as e:
        # Catch specific Google API errors
        raise VertexAIError(f"Gemini API call failed: {e.message}", details=str(e))
    except TypeError as e:
        # Handle type errors which often indicate wrong parameter formats
        import traceback
        error_details = {
            "error_message": str(e),
            "traceback": traceback.format_exc(),
            "function": "generate_product_background_prompt"
        }
        print(f"TypeError in generate_product_background_prompt: {str(e)}")
        print(f"Full traceback: {traceback.format_exc()}")
        raise VertexAIError(f"Parameter type error - likely incorrect API usage: {str(e)}", details=error_details)
    except AttributeError as e:
        # Handle SDK compatibility issues with detailed error info
        import traceback
        error_details = {
            "error_message": str(e),
            "traceback": traceback.format_exc(),
            "function": "generate_product_background_prompt"
        }
        print(f"AttributeError in generate_product_background_prompt: {str(e)}")
        print(f"Full traceback: {traceback.format_exc()}")
        raise VertexAIError(f"SDK compatibility error - this might be due to incorrect API usage: {str(e)}", details=error_details)
    except Exception as e:
        # Catch any other unexpected errors
        # Log the error for debugging: print(f"Unexpected error in generate_product_background_prompt: {e}")
        raise VertexAIError(f"An unexpected error occurred while generating the product background prompt: {str(e)}", details=type(e).__name__)

import mimetypes
import uuid
from io import BytesIO
from PIL import Image as PIL_Image_Module

# Assuming gcs_utils.py will have a generic upload_bytes_to_gcs or similar
# For now, let's assume direct usage of storage client for this service, or refine later.
from google.cloud import storage as gcs_storage_client
from google.genai.types import (
    Image, # This is from google.genai.types
    RawReferenceImage,
    MaskReferenceImage,
    MaskReferenceConfig,
    EditImageConfig,
    # GenerateImagesConfig # Not used here directly, but good to be aware of
)
from typing import Optional # Already imported but good for clarity


EDIT_MODEL_NAME = "imagen-3.0-capability-001"

def generate_photoshoot_image_imagen3(
    input_image_gcs_uri: str,
    prompt: str,
    num_images: int,
    aspect_ratio: str,
    operation_mode: str, # "background_swap" or "outpaint"
    output_mime_type: str, # For saving the output
    output_bucket_name: str,
    output_folder: str,
    project_id: str,
    location: str
) -> list[tuple[str, str]]:
    """
    Generates a new image by editing the background of an input product image using Imagen3.
    Supports both background swap and outpainting operations.

    Args:
        input_image_gcs_uri: GCS URI of the product image.
        prompt: The new background prompt (likely from Gemini).
        num_images: Number of images to generate.
        aspect_ratio: Desired aspect ratio (may be constrained by edit mode).
        operation_mode: Either "background_swap" or "outpaint".
        output_mime_type: MIME type for the output image (e.g., "image/png").
        output_bucket_name: GCS bucket to save generated images.
        output_folder: GCS folder within the bucket to save images.
        project_id: GCP Project ID.
        location: GCP Location/Region.

    Returns:
        A list of tuples, each (gcs_uri, filename) for generated images.
    """

    print(f"Starting image generation with params:")
    print(f"  input_image_gcs_uri: {input_image_gcs_uri}")
    print(f"  prompt: {prompt[:100]}...")
    print(f"  num_images: {num_images}")
    print(f"  aspect_ratio: {aspect_ratio}")
    print(f"  operation_mode: {operation_mode}")
    print(f"  output_mime_type: {output_mime_type}")
    
    client = genai.Client(vertexai=True, project=project_id, location=location)

    # Download the image from GCS to pass as bytes
    storage_client = gcs_storage_client.Client()
    gcs_path = input_image_gcs_uri.replace("gs://", "")
    bucket_name, blob_name = gcs_path.split("/", 1)
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(blob_name)
    image_bytes = blob.download_as_bytes()
    
    # Create the image reference using the exact pattern from Google documentation
    reference_image = Image(image_bytes=image_bytes)
    raw_ref = RawReferenceImage(
        reference_image=reference_image, 
        reference_id=0
    )

    # Configure mask and edit mode based on operation_mode
    if operation_mode == "background_swap":
        # For background swap: use automatic background detection
        mask_ref = MaskReferenceImage(
            reference_id=1,
            reference_image=None,
            config=MaskReferenceConfig(
                mask_mode="MASK_MODE_BACKGROUND",
            ),
        )
        edit_mode = "EDIT_MODE_BGSWAP"
    elif operation_mode == "outpaint":
        # For outpainting: use foreground detection (preserves the main subject)
        mask_ref = MaskReferenceImage(
            reference_id=1,
            reference_image=None,
            config=MaskReferenceConfig(
                mask_mode="MASK_MODE_FOREGROUND",
            ),
        )
        edit_mode = "EDIT_MODE_OUTPAINT"
    else:
        raise ValueError(f"Invalid operation_mode: {operation_mode}. Must be 'background_swap' or 'outpaint'.")

    # Use EditImageConfig with the determined edit mode
    config = EditImageConfig(
        edit_mode=edit_mode,
        number_of_images=num_images,
        aspect_ratio=aspect_ratio,
    )

    print(f"Calling edit_image API with model: {EDIT_MODEL_NAME}")
    image = client.models.edit_image(
        model=EDIT_MODEL_NAME,
        prompt=prompt,
        reference_images=[raw_ref, mask_ref],
        config=config,
    )

    print(f"Successfully generated {len(image.generated_images)} images")
    results = []
    upload_client = gcs_storage_client.Client()
    upload_bucket = upload_client.bucket(output_bucket_name)

    for i, generated_image in enumerate(image.generated_images):
        # Extract image bytes following documentation pattern
        generated_bytes = generated_image.image.image_bytes
        print(f"Generated image {i} using {len(generated_bytes)} bytes")

        file_extension = mimetypes.guess_extension(output_mime_type) or f".{output_mime_type.split('/')[-1]}"
        img_filename = f"photoshoot_edited_{uuid.uuid4()}_{i}{file_extension}"
        blob_name = f"{output_folder.strip('/')}/{img_filename}"

        blob = upload_bucket.blob(blob_name)
        blob.upload_from_string(generated_bytes, content_type=output_mime_type)

        gcs_uri = f"gs://{output_bucket_name}/{blob_name}"
        results.append((gcs_uri, img_filename))
        print(f"Uploaded edited image to {gcs_uri}")

    return results

