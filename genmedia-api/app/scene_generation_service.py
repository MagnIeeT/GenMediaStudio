from google import genai
from .prompts import SCENE_GENERATION_PROMPT
import json
from pydantic import BaseModel, Field
from typing import List, Optional
from google.genai import types
from .image_generation import generate_image_imagen
from .gcs_utils import (
    upload_base64_to_gcs,
    copy_gcs_object_and_get_new_uri,
    generate_public_url,
)
from .utils import VertexAIError, SignedUrlError
from google.cloud import firestore
import uuid
import os
import logging

logger = logging.getLogger(__name__)


class ImageResponse(BaseModel):
    gcs_uri: str
    signed_url: str


class Scene(BaseModel):
    video_prompt: str = Field(
        ..., description="The prompt for generating the video for this scene."
    )
    image_prompt: str = Field(
        ...,
        description="The prompt for generating the image for the start of this scene.",
    )
    audio_narration: str = Field(..., description="The audio narration for this scene.")
    music_description: str = Field(
        ..., description="A description of the background music for this scene."
    )
    generated_image: Optional[ImageResponse] = Field(
        None, description="The generated image for the scene."
    )


class SceneGenerationRequest(BaseModel):
    ad_description: str = Field(
        ..., description="A description of the ad to be generated."
    )
    number_of_scenes: int = Field(..., description="The number of scenes to generate.")
    theme: str = Field(
        None, description="The theme of the ad (e.g., anime, diwali, live action)."
    )
    gemini_model: str = Field(
        "gemini-2.5-flash", description="The Gemini model to use for scene generation."
    )
    system_prompt: str = Field(
        SCENE_GENERATION_PROMPT,
        description="The system prompt to use for scene generation.",
    )
    aspect_ratio: str = Field(
        "16:9", description="The aspect ratio for the generated images."
    )
    generate_image: bool = Field(
        True, description="Whether to generate an image for each scene."
    )


class SceneGenerationResponse(BaseModel):
    scenes: List[Scene] = Field(..., description="A list of the generated scenes.")


async def generate_scenes(
    ad_description: str,
    number_of_scenes: int,
    theme: str,
    gemini_model_name: str,
    system_prompt: str,
    aspect_ratio: str,
    generate_image: bool,
    project_id: str = "",
    location: str = "",
) -> SceneGenerationResponse:
    """
    Generates a series of scenes for a video ad.
    """
    try:
        client = genai.Client(vertexai=True, project=project_id, location=location)

        prompt = (
            system_prompt
            + f"\n\nNow, generate {number_of_scenes} scenes for the following ad description with a theme of {theme}:\n"
            f"{ad_description}"
        )

        contents = [
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=prompt)],
            )
        ]

        response = client.models.generate_content(
            model=gemini_model_name,
            contents=contents,
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )

        if response.candidates and response.candidates[0].content.parts:
            response_text = "".join(
                part.text for part in response.candidates[0].content.parts
            )
            try:
                extracted_data = json.loads(response_text)
                scenes = [
                    Scene(**scene_data)
                    for scene_data in extracted_data.get("scenes", [])
                ]

                if generate_image:
                    bucket_name = os.environ.get("GCS_BUCKET_NAME")
                    if not bucket_name:
                        raise ValueError("GCS_BUCKET_NAME not set")

                    for i, scene in enumerate(scenes, 1):
                        try:
                            logger.info(f"Generating image for scene {i}: {scene.image_prompt[:100]}...")
                            image_data_list = generate_image_imagen(
                                prompt=scene.image_prompt,
                                bucket_name=bucket_name,
                                model="imagen4",
                                number_of_images=1,
                                aspect_ratio=aspect_ratio,
                            )
                            if image_data_list:
                                image_filename, gcs_uri = image_data_list[0]
                                blob_name = f"generated-images/{image_filename}"
                                signed_url = generate_public_url(bucket_name, blob_name)
                                scene.generated_image = ImageResponse(
                                    gcs_uri=gcs_uri, signed_url=signed_url
                                )
                                logger.info(f"Successfully generated image for scene {i}")
                            else:
                                logger.warning(f"No image generated for scene {i}. This could be due to content policy restrictions or safety filters.")
                        except Exception as e:
                            logger.error(f"Failed to generate image for scene {i}: {str(e)}")
                            # Continue with other scenes even if one fails

                return SceneGenerationResponse(scenes=scenes)
            except json.JSONDecodeError as e:
                raise ValueError(
                    f"Gemini returned a non-JSON response: {response_text}"
                ) from e
        else:
            raise ValueError("Gemini did not return a valid response.")

    except Exception as e:
        raise ValueError(f"Failed to generate scenes with Gemini: {str(e)}") from e
