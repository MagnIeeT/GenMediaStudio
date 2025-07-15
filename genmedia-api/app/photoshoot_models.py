from pydantic import BaseModel, Field, HttpUrl, field_validator, model_validator
from typing import Optional, List
from enum import Enum
from .prompts import PRODUCT_PHOTOSHOOT_GEMINI_PROMPT


# Assuming AspectRatioEnum, SafetyFilterEnum, MimeTypeEnum might be needed from routes or a shared location.
# For now, defining placeholders if direct import is complex or to keep models self-contained initially.
# Later, these can be refactored to use shared enums if available.


class AspectRatioEnum(str, Enum):
    ratio_1x1 = "1:1"
    ratio_3x4 = "3:4"
    ratio_4x3 = "4:3"
    ratio_9x16 = "9:16"
    ratio_16x9 = "16:9"


class SafetyFilterEnum(str, Enum):
    block_low_and_above = "block_low_and_above"
    block_medium_and_above = "block_medium_and_above"
    block_only_high = "block_only_high"
    block_none = "block_none"


class MimeTypeEnum(str, Enum):
    png = "image/png"
    jpeg = "image/jpeg"
    webp = "image/webp"  # Adding webp as it's common


class OperationModeEnum(str, Enum):
    background_swap = "background_swap"
    outpaint = "outpaint"


class ProductPhotoshootPromptRequest(BaseModel):
    image_base64: Optional[str] = Field(
        None, description="Base64 encoded image string."
    )
    image_gcs_uri: Optional[str] = Field(
        None, description="GCS URI for an existing image."
    )
    mime_type: Optional[MimeTypeEnum] = Field(
        None, description="MIME type of the input image if base64 is provided."
    )
    gemini_model: Optional[str] = Field(
        "gemini-2.5-flash", description="Gemini model for prompt suggestion."
    )
    gemini_prompt: str = Field(
        default=PRODUCT_PHOTOSHOOT_GEMINI_PROMPT,
        description="Instructional prompt for Gemini to generate the background suggestion. Defaults to a standard creative brief.",
    )

    @model_validator(mode="before")
    @classmethod
    def check_image_source(cls, values):
        if not values.get("image_base64") and not values.get("image_gcs_uri"):
            raise ValueError(
                "Either 'image_base64' or 'image_gcs_uri' must be provided."
            )
        if values.get("image_base64") and values.get("image_gcs_uri"):
            raise ValueError(
                "Provide either 'image_base64' or 'image_gcs_uri', not both."
            )
        if values.get("image_base64") and not values.get("mime_type"):
            raise ValueError("'mime_type' is required when 'image_base64' is provided.")
        return values

    @field_validator("image_gcs_uri")
    def validate_gcs_uri(cls, v):
        if v and not v.startswith("gs://"):
            raise ValueError("Invalid image_gcs_uri. Must start with 'gs://'.")
        return v


class ProductPhotoshootPromptResponse(BaseModel):
    input_image_gcs_uri: str = Field(
        ..., description="GCS URI of the saved input image."
    )
    suggested_prompt: str = Field(
        ..., description="The background prompt suggested by Gemini."
    )


class ProductPhotoshootGenerateRequest(BaseModel):
    input_image_gcs_uri: str = Field(
        ...,
        description="GCS URI of the input product image (should be from photoshoot-inputs folder).",
    )
    prompt: str = Field(
        ...,
        description="The prompt to use for image generation (e.g., from /suggest-prompt endpoint).",
    )
    number_of_images: int = Field(
        1, ge=1, le=4, description="Number of images to generate."
    )
    aspect_ratio: Optional[AspectRatioEnum] = Field(
        AspectRatioEnum.ratio_1x1, description="Aspect ratio for the generated images."
    )
    operation_mode: Optional[OperationModeEnum] = Field(
        OperationModeEnum.background_swap,
        description="Operation mode: background_swap or outpaint.",
    )
    output_mime_type: Optional[MimeTypeEnum] = Field(
        MimeTypeEnum.png, description="Output MIME type for generated images."
    )

    @field_validator("input_image_gcs_uri")
    def validate_input_gcs_uri(cls, v):
        if not v.startswith("gs://"):
            raise ValueError("Invalid input_image_gcs_uri. Must start with 'gs://'.")
        # Further validation (e.g., checking if it's in 'photoshoot-inputs') will be done in the route.
        return v


class GeneratedImageDetail(BaseModel):
    gcs_uri: str = Field(..., description="GCS URI of the generated image.")
    signed_url: HttpUrl = Field(
        ..., description="Signed URL to access the generated image."
    )


class ProductPhotoshootGenerateResponse(BaseModel):
    input_image_gcs_uri: str = Field(
        ..., description="GCS URI of the input product image used for generation."
    )
    generated_images: List[GeneratedImageDetail] = Field(
        ..., description="List of generated images with their GCS URIs and signed URLs."
    )
    prompt_used: str = Field(
        ..., description="The prompt that was used to generate the images."
    )


# Example of how shared Enums could be used if defined in a central place e.g. app.enums
# from ..enums import AspectRatioEnum, SafetyFilterEnum, MimeTypeEnum
# Then use them directly in the models above.
# For now, the local definitions are fine.
