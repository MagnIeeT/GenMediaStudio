import base64
import mimetypes
import os
from google import genai
from google.genai import types
from google.cloud import storage
from PIL import Image
from io import BytesIO
import uuid
import datetime

def save_binary_file(file_name, data):
    """Saves binary data to a local file."""
    with open(file_name, "wb") as f:
        f.write(data)
    print(f"File saved to: {file_name}")

def upload_to_gcs(bucket_name, source_file_name, destination_blob_name):
    """Uploads a file to the bucket and returns its filename and GCS URI."""
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(destination_blob_name)

    blob.upload_from_filename(source_file_name)
    print(f"File {source_file_name} uploaded to {destination_blob_name}.")
    
    filename = os.path.basename(destination_blob_name)
    gcs_uri = f"gs://{bucket_name}/{destination_blob_name}"
    
    return filename, gcs_uri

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
    return None, None

def generate_image_imagen(prompt: str, bucket_name: str):
    """Generates an image using the imagen model and uploads to GCS."""
    project_id = os.environ.get("PROJECT_ID")
    location = os.environ.get("LOCATION")
    client = genai.Client(vertexai=True, project=project_id, location=location)

    result = client.models.generate_images(
        model="imagen-3.0-generate-002",
        prompt=prompt,
        config=dict(
            number_of_images=1,
            output_mime_type="image/jpeg",
            person_generation="ALLOW_ADULT",
            aspect_ratio="1:1",
        ),
    )

    if result.generated_images and len(result.generated_images) == 1:
        generated_image = result.generated_images[0]
        image = Image.open(BytesIO(generated_image.image.image_bytes))
        
        # Use the /tmp directory for the local file
        local_file_name = f"/tmp/{uuid.uuid4()}.jpg"
        image.save(local_file_name)
        
        gcs_blob_name = f"generated-images/{os.path.basename(local_file_name)}"
        image_filename, gcs_uri = upload_to_gcs(bucket_name, local_file_name, gcs_blob_name)
        
        os.remove(local_file_name) # Clean up local file
        return image_filename, gcs_uri
    return None, None
