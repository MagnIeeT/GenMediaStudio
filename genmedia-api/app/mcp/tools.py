from typing import Optional, Tuple
import os
import base64
import httpx
import google.auth
import google.auth.transport.requests
from app.audio_generation import generate_audio_tts, DEFAULT_TTS_VOICE
from app.image_generation import (
    generate_image_imagen,
    generate_virtual_try_on_image,
    VtonParameters,
)
from app.gcs_utils import generate_signed_url, upload_base64_to_gcs
from app.utils import VertexAIError
from app import photoshoot_service
from app import brand_kit as brand_kit_service
from app import ad_generation_service
from app.db import get_db
from app.brand_kit import BrandKitCreate
from app.prompts import (
    DEFAULT_AD_PROMPT_WITH_URL,
    DEFAULT_AD_PROMPT_WITHOUT_URL,
)
from google.cloud import storage


def create_brand_kit_tool(
    team_id: str,
    name: str,
    primary_color: str,
    secondary_color: str,
    accent_color: str,
    primary_logo: str,
    font_family: str,
    secondary_logo: str = None,
    web_source: str = None,
):
    """
    Creates a new brand kit for a specified team, storing its assets and guidelines.

    This tool is used to establish a new brand identity within the system, which can
    then be used by other generative tools to ensure brand consistency.

    Args:
        team_id: The identifier for the team that will own the brand kit.
        name: The name of the brand kit (e.g., "Summer Campaign", "Corporate Style").
        primary_color: The primary color of the brand in hex format (e.g., "#FFFFFF").
        secondary_color: The secondary color of the brand in hex format.
        accent_color: The accent color for highlights and call-to-actions.
        primary_logo: The filename or identifier for the primary logo.
        font_family: The primary font family to be used (e.g., "Arial", "Roboto").
        secondary_logo: Optional secondary logo filename or identifier.
        web_source: Optional URL to a website to be used as a source for brand analysis.

    Returns:
        A dictionary containing the full details of the newly created brand kit,
        including its unique ID.
    """
    # Get a Firestore client instance
    db_client = next(get_db())

    # Create a data object that matches the Pydantic model for validation
    brand_kit_create = BrandKitCreate(
        name=name,
        colors={
            "primary_color": primary_color,
            "secondary_color": secondary_color,
            "accent_color": accent_color,
        },
        logo_set={"primary_logo": primary_logo, "secondary_logo": secondary_logo},
        font_family=font_family,
        web_source=web_source,
    )

    # Call the service function to create the brand kit in the database
    brand_kit = brand_kit_service.create_brand_kit(team_id, brand_kit_create, db_client)

    # Return the created brand kit as a dictionary
    return brand_kit.model_dump()


async def suggest_ad_prompt_tool(
    prompt: str,
    team_id: str,
    brand_kit_id: str = None,
    gemini_model: str = "gemini-2.5-flash",
    gemini_prompt_with_url: str = DEFAULT_AD_PROMPT_WITH_URL,
    gemini_prompt_without_url: str = DEFAULT_AD_PROMPT_WITHOUT_URL,
):
    """
    Generates an enhanced ad prompt using brand kit guidelines and optional website analysis.

    This tool takes a user's initial prompt and refines it using a specified brand kit
    and, if available, an analysis of the brand's website. It uses a Gemini model
    to generate a more detailed and brand-consistent prompt suitable for ad creation.

    Args:
        prompt: The user's initial, high-level prompt for the advertisement.
        team_id: The identifier for the team that owns the brand kit.
        brand_kit_id: The unique ID of the brand kit to use for generating the prompt.
                      If provided, the tool will use the brand's colors, fonts, and
                      other assets to inform the prompt generation.
        gemini_model: The Gemini model to use for prompt generation.
        gemini_prompt_with_url: A custom prompt template to use when a brand kit with a
                                web source is provided.
        gemini_prompt_without_url: A custom prompt template to use when a brand kit
                                   without a web source is provided.

    Returns:
        A dictionary containing the original prompt, the enhanced prompt, and details
        about the brand kit and URL analyzed. If an error occurs, it returns a
        dictionary with an "error" key.
    """
    brand_kit = None
    if brand_kit_id:
        # Assuming get_db creates a firestore client instance
        db_client = next(get_db())
        brand_kit = brand_kit_service.get_brand_kit(team_id, brand_kit_id, db_client)
        if not brand_kit:
            raise ValueError(f"Brand kit with ID '{brand_kit_id}' not found")

    gcp_project_id = os.environ.get("GCP_PROJECT_ID")
    gcp_location = os.environ.get("GCP_LOCATION")

    if not gcp_project_id or not gcp_location:
        raise ValueError("GCP_PROJECT_ID or GCP_LOCATION not configured for Gemini.")

    try:
        enhanced_prompt = (
            ad_generation_service.generate_ad_prompt_with_brand_guidelines(
                user_prompt=prompt,
                brand_kit=brand_kit,
                gemini_model_name=gemini_model,
                project_id=gcp_project_id,
                location=gcp_location,
                prompt_template_with_url=gemini_prompt_with_url
                or DEFAULT_AD_PROMPT_WITH_URL,
                prompt_template_without_url=gemini_prompt_without_url
                or DEFAULT_AD_PROMPT_WITHOUT_URL,
            )
        )

        return {
            "brand_kit_id": brand_kit_id,
            "url_analyzed": brand_kit.web_source if brand_kit else None,
            "original_prompt": prompt,
            "enhanced_prompt": enhanced_prompt,
            "brand_kit_name": brand_kit.name if brand_kit else None,
        }

    except Exception as e:
        return {"error": f"Failed to suggest ad prompt: {str(e)}"}


def generate_ad_tool(prompt: str, brand_kit_id: str = None):
    """
    Generates an ad based on a prompt and an optional brand kit.

    Args:
        prompt: The prompt to generate the ad from.
        brand_kit_id: Optional ID of the brand kit to use for the ad.

    Returns:
        A dictionary with a message, as this feature is not yet implemented.
    """
    # Placeholder for ad generation logic
    return {"message": "Ad generation not yet implemented."}


def _handle_image_input(
    image_input: str,
    mime_type: Optional[str],
    bucket_name: str,
    default_folder: str,
) -> Tuple[str, Optional[bytes]]:
    """
    Handles image input, which can be a GCS URI, a base64 encoded string, or an HTTP URL.
    """
    if image_input.startswith("gs://"):
        gcs_uri = image_input
        storage_client = storage.Client()
        image_blob_name = gcs_uri.replace(f"gs://{bucket_name}/", "")
        img_bucket = storage_client.bucket(bucket_name)
        blob = img_bucket.blob(image_blob_name)
        if not blob.exists():
            raise ValueError(f"Image not found in GCS at {gcs_uri}")
        image_bytes = blob.download_as_bytes()
        return gcs_uri, image_bytes
    elif image_input.startswith("http"):
        response = httpx.get(image_input)
        response.raise_for_status()
        image_bytes = response.content
        image_base64 = base64.b64encode(image_bytes).decode("utf-8")
        _, gcs_uri = upload_base64_to_gcs(
            bucket_name=bucket_name,
            base64_string=image_base64,
            default_folder=default_folder,
            mime_type=mime_type,
        )
        return gcs_uri, image_bytes
    else:
        if not mime_type:
            raise ValueError("mime_type is required for base64 image input.")
        image_bytes = base64.b64decode(image_input)
        _, gcs_uri = upload_base64_to_gcs(
            bucket_name=bucket_name,
            base64_string=image_input,
            default_folder=default_folder,
            mime_type=mime_type,
        )
        return gcs_uri, image_bytes


async def extract_brand_info_tool(
    url: str,
    gemini_model: str = "gemini-2.5-flash",
    gemini_prompt: str = "",
):
    """
    Analyzes a website URL to extract brand information like colors and fonts.

    Args:
        url: The full URL of the website to analyze (e.g., "https://www.example.com").
        gemini_model: The Gemini model to use for the analysis. Supported: "gemini-2.5-flash", "gemini-2.5-pro".
        gemini_prompt: An optional custom prompt to guide the extraction process.
    """
    gcp_project_id = os.getenv("GCP_PROJECT_ID")
    gcp_location = os.getenv("GCP_LOCATION")
    if not all([gcp_project_id, gcp_location]):
        raise ValueError("GCP_PROJECT_ID and GCP_LOCATION must be set.")
    prompt_to_use = gemini_prompt or brand_kit_service.DEFAULT_BRAND_EXTRACT_PROMPT
    extracted_info = await brand_kit_service.extract_brand_info_from_url(
        url=url,
        gemini_model_name=gemini_model,
        project_id=gcp_project_id,
        location=gcp_location,
        system_prompt=prompt_to_use,
    )
    return extracted_info.model_dump()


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
    seed: int = 0,
):
    """
    Generates one or more images and returns a temporary signed URL for each.

    This is the primary tool for creating new images. It returns a temporary, secure URL (`signed_url`)
    that can be used directly to display or download the image. This URL is recommended for most use cases.

    Args:
        prompt: The detailed text description of the image to generate.
        model: The specific Imagen model to use. Supported models are 'imagen4', 'imagen4-ultra', and 'imagen-fast'.
        number_of_images: The number of images to generate (1-4).
        aspect_ratio: The desired aspect ratio of the image (e.g., "1:1", "16:9"). Supported: "1:1", "9:16", "16:9", "4:3", "3:4".
        negative_prompt: A description of what to avoid in the image.
        person_generation: Specifies how to handle the generation of people in images. Supported: "dont_allow", "allow_adult", "allow_all".
        safety_filter_level: The level of safety filtering to apply. Supported: "block_low_and_above", "block_medium_and_above", "block_only_high", "block_none".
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
        voice_name: The name of the prebuilt voice to use. Supported: "Zephyr", "Puck", "Charon", "Kore", and 26 others. Defaults to "Zephyr".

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
        voice_name=voice_name,
    )

    blob_name = f"generated-audio/{audio_filename}"
    signed_url = generate_signed_url(bucket_name, blob_name)

    return {
        "audio_url": f"/audio/{audio_filename}",
        "gcs_uri": gcs_uri,
        "signed_url": signed_url,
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
    person_image: str,
    product_image: str,
    person_image_mime_type: str,
    product_image_mime_type: str,
    sample_count: int = 1,
    base_steps: int = 32,
    seed: int = 0,
    safety_setting: str = "block_medium_and_above",
    person_generation: str = "allow_adult",
    add_watermark: bool = True,
):
    """
    Performs Virtual Try-On given a person image and a product image.

    This tool is more flexible and can accept images as either a GCS URI (gs://...)
    or a base64 encoded string.

    Args:
        person_image: GCS URI or base64 encoded string of the person's image.
        product_image: GCS URI or base64 encoded string of the product's image.
        person_image_mime_type: MIME type of the person's image (e.g., "image/png"). Required if input is base64.
        product_image_mime_type: MIME type of the product's image (e.g., "image/png"). Required if input is base64.
        sample_count: Number of images to generate (1-4).
        base_steps: Controls image generation quality vs. latency.
        seed: Random seed for generation.
        safety_setting: Safety filter level. Supported: "block_low_and_above", "block_medium_and_above", "block_only_high", "block_none".
        person_generation: Controls generation of people. Supported: "dont_allow", "allow_adult", "allow_all".
        add_watermark: Whether to add a watermark.

    Returns:
        A list of dictionaries, where each dictionary contains the `gcs_uri` and `signed_url`
        for a generated VTON image.
        Returns an error dictionary if VTON fails or no images are generated.
    """
    bucket_name = os.getenv("GCS_BUCKET_NAME")
    if not bucket_name:
        raise ValueError("GCS_BUCKET_NAME environment variable not set")

    person_image_gcs_uri, _ = _handle_image_input(
        person_image, person_image_mime_type, bucket_name, "vton-inputs"
    )
    product_image_gcs_uri, _ = _handle_image_input(
        product_image, product_image_mime_type, bucket_name, "vton-inputs"
    )

    vton_params = VtonParameters(
        sampleCount=sample_count,
        baseSteps=base_steps,
        seed=seed,
        safetySetting=safety_setting,
        personGeneration=person_generation,
        addWatermark=add_watermark,
    )
    try:
        generated_gcs_uris = await generate_virtual_try_on_image(
            person_image_gcs_uri=person_image_gcs_uri,
            person_image_mime_type=person_image_mime_type,
            product_image_gcs_uri=product_image_gcs_uri,
            product_image_mime_type=product_image_mime_type,
            params=vton_params,
        )
    except VertexAIError as e:
        return {"error": "VTON generation failed.", "details": e.details}
    except ValueError as e:
        return {"error": "VTON input validation failed.", "details": str(e)}
    except Exception as e:
        return {"error": "An unexpected error occurred during VTON.", "details": str(e)}

    results = []
    if generated_gcs_uris:
        for gcs_uri in generated_gcs_uris:
            blob_name = gcs_uri.replace(f"gs://{bucket_name}/", "")
            try:
                signed_url = generate_signed_url(bucket_name, blob_name)
                results.append({"gcs_uri": gcs_uri, "signed_url": signed_url})
            except Exception as e:
                results.append(
                    {
                        "gcs_uri": gcs_uri,
                        "signed_url": None,
                        "error": f"Failed to generate signed URL: {str(e)}",
                    }
                )
    if not results:
        return {"error": "VTON processing returned no images."}
    return {"generated_vton_images": results}


def suggest_product_photoshoot_prompt_tool(
    image: str,
    mime_type: str = "image/png",
    gemini_model: str = "gemini-2.5-flash",
    gemini_prompt: str = "",
):
    """
    Analyzes a product image and suggests a descriptive prompt for a new background.

    Args:
        image: The product image, either as a GCS URI (gs://...) or a base64 encoded string.
        mime_type: The MIME type of the image (e.g., "image/png"). Required for base64 input.
        gemini_model: The Gemini model to use for prompt generation.
        gemini_prompt: An optional custom prompt to guide the Gemini model.

    Returns:
        A dictionary containing the GCS URI of the processed input image and the suggested prompt.
    """
    bucket_name = os.getenv("GCS_BUCKET_NAME")
    if not bucket_name:
        raise ValueError("GCS_BUCKET_NAME environment variable not set")

    input_image_gcs_uri, image_bytes = _handle_image_input(
        image, mime_type, bucket_name, "photoshoot-inputs"
    )
    if not image_bytes:
        raise ValueError("Could not retrieve image bytes for analysis.")

    actual_mime_type = mime_type or "image/png"

    service_call_args = {
        "image_bytes": image_bytes,
        "mime_type": actual_mime_type,
        "gemini_model_name": gemini_model,
    }
    if gemini_prompt:
        service_call_args["gemini_prompt"] = gemini_prompt

    suggested_prompt_str = photoshoot_service.generate_product_background_prompt(
        **service_call_args
    )
    return {
        "input_image_gcs_uri": input_image_gcs_uri,
        "suggested_prompt": suggested_prompt_str,
    }


async def generate_product_photoshoot_image_tool(
    input_image_gcs_uri: str,
    prompt: str,
    number_of_images: int = 1,
    aspect_ratio: str = "1:1",
    operation_mode: str = "background_swap",
    output_mime_type: str = "image/png",
):
    """
    Generates a new product image with a swapped background based on a prompt.

    Args:
        input_image_gcs_uri: The GCS URI of the input product image.
        prompt: The descriptive prompt for the new background.
        number_of_images: The number of images to generate.
        aspect_ratio: The desired aspect ratio for the output image.
        operation_mode: The generation mode. Supported: "background_swap", "product_only".
        output_mime_type: The MIME type of the generated image.

    Returns:
        A dictionary containing the list of generated images with their GCS URIs and signed URLs.
    """
    gcp_project_id = os.getenv("GCP_PROJECT_ID")
    gcp_location = os.getenv("GCP_LOCATION")
    output_bucket_name = os.getenv("GCS_BUCKET_NAME")
    if not all([gcp_project_id, gcp_location, output_bucket_name]):
        raise ValueError(
            "GCP_PROJECT_ID, GCP_LOCATION, and GCS_BUCKET_NAME must be set."
        )

    generated_image_details_list = photoshoot_service.generate_photoshoot_image_imagen3(
        input_image_gcs_uri=input_image_gcs_uri,
        prompt=prompt,
        num_images=number_of_images,
        aspect_ratio=aspect_ratio,
        operation_mode=operation_mode,
        output_mime_type=output_mime_type,
        output_bucket_name=output_bucket_name,
        output_folder="photoshoot-generated",
        project_id=gcp_project_id,
        location=gcp_location,
    )
    response_images = []
    for gcs_uri, filename in generated_image_details_list:
        blob_name = gcs_uri.replace(f"gs://{output_bucket_name}/", "")
        signed_url = generate_signed_url(output_bucket_name, blob_name)
        response_images.append({"gcs_uri": gcs_uri, "signed_url": signed_url})
    if not response_images:
        raise ValueError("Image generation failed to produce any images.")
    return {"generated_images": response_images}


def _get_mime_type_from_bytes(image_bytes: bytes) -> Optional[str]:
    """
    Determines the mime type of an image from its raw bytes by checking magic numbers.
    """
    if image_bytes.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'image/png'
    if image_bytes.startswith(b'\xff\xd8'):
        return 'image/jpeg'
    return None


async def product_recontextualisation_tool(
    image: str,
    prompt: str,
    mime_type: str = "image/png",
):
    """
    Generates a new image by placing a product in a new scene based on a prompt.

    Args:
        image: The product image, either as a GCS URI (gs://...) or a base64 encoded string.
        prompt: The descriptive prompt for the new background or scene.
        mime_type: The MIME type of the image (e.g., "image/png"). Required for base64 input.

    Returns:
        A dictionary containing the list of generated images with their GCS URIs and signed URLs.
    """
    gcp_project_id = os.environ.get("GCP_PROJECT_ID")
    gcp_location = os.environ.get("GCP_LOCATION")
    if not gcp_project_id or not gcp_location:
        raise ValueError(
            "GCP_PROJECT_ID or GCP_LOCATION not configured for Vertex AI."
        )

    bucket_name = os.getenv("GCS_BUCKET_NAME")
    if not bucket_name:
        raise ValueError("GCS_BUCKET_NAME environment variable not set")

    input_image_gcs_uri, _ = _handle_image_input(
        image, mime_type, bucket_name, "recontext-inputs"
    )

    endpoint_path = f"projects/{gcp_project_id}/locations/{gcp_location}/publishers/google/models/imagen-product-recontext-preview-06-30"

    product_images_payload = [
        {
            "image": {"gcsUri": input_image_gcs_uri},
            "mimeType": mime_type,
        }
    ]

    instances_payload = [
        {
            "prompt": prompt,
            "productImages": product_images_payload,
        }
    ]

    parameters = {
        "sampleCount": 1,
        "baseSteps": 32,
        "enhancePrompt": True,
        "safetySetting": "block_medium_and_above",
        "personGeneration": "allow_adult",
        "addWatermark": False,
    }

    try:
        creds, _ = google.auth.default(
            scopes=["https://www.googleapis.com/auth/cloud-platform"]
        )
        auth_req = google.auth.transport.requests.Request()
        creds.refresh(auth_req)
        access_token = creds.token
    except Exception as e:
        raise VertexAIError(
            "Failed to get application default credentials for Vertex AI.",
            details=str(e),
        )

    api_url = f"https://{gcp_location}-aiplatform.googleapis.com/v1/{endpoint_path}:predict"

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    payload = {"instances": instances_payload, "parameters": parameters}

    api_response = httpx.post(api_url, headers=headers, json=payload, timeout=300)
    api_response.raise_for_status()
    prediction_response_json = api_response.json()

    response_images = []
    predictions = prediction_response_json.get("predictions", [])
    if predictions:
        for prediction in predictions:
            generated_gcs_uri = None
            if "bytesBase64Encoded" in prediction and "mimeType" in prediction:
                generated_base64 = prediction["bytesBase64Encoded"]
                generated_mime_type = prediction["mimeType"]

                _, generated_gcs_uri = upload_base64_to_gcs(
                    bucket_name=bucket_name,
                    base64_string=generated_base64,
                    mime_type=generated_mime_type,
                    default_folder="product-recontext-generated",
                )
            elif "storageUri" in prediction:
                generated_gcs_uri = prediction["storageUri"]

            if generated_gcs_uri:
                uri_parts = generated_gcs_uri[len("gs://") :].split("/", 1)
                if len(uri_parts) == 2:
                    gcs_bucket, gcs_blob = uri_parts
                else:
                    gcs_bucket = uri_parts[0]
                    gcs_blob = ""

                generated_signed_url = generate_signed_url(gcs_bucket, gcs_blob)
                response_images.append(
                    {"gcs_uri": generated_gcs_uri, "signed_url": generated_signed_url}
                )

    if not response_images:
        raise ValueError(
            "Product Recontextualization model returned no generated images."
        )

    return {"generated_images": response_images}
