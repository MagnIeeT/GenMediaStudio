import os
from google.cloud import storage
from io import BytesIO
import datetime
from typing import Optional
from .utils import SignedUrlError
import google.auth
from google.auth.impersonated_credentials import Credentials as ImpersonatedCredentials


def generate_signed_url(bucket_name, blob_name):
    """Generates a v4 signed URL for a blob, handling both local and prod environments."""
    
    print(f"Attempting to generate signed URL for gs://{bucket_name}/{blob_name}")
    service_account_email = os.environ.get("SIGNING_SERVICE_ACCOUNT_EMAIL")
    expiration = datetime.timedelta(minutes=15)

    # For local development, use impersonated credentials to sign the URL.
    if service_account_email:
        print(f"Attempting to impersonate service account '{service_account_email}' for signing URL.")
        try:
            source_credentials, _ = google.auth.default()
            signing_credentials = ImpersonatedCredentials(
                source_credentials=source_credentials,
                target_principal=service_account_email,
                target_scopes=["https://www.googleapis.com/auth/devstorage.read_only"],
            )
            storage_client = storage.Client(credentials=signing_credentials)
            bucket = storage_client.bucket(bucket_name)
            blob = bucket.blob(blob_name)

            if not blob.exists():
                raise SignedUrlError("Image not found in GCS bucket.", details={"bucket": bucket_name, "blob": blob_name})

            url = blob.generate_signed_url(
                version="v4",
                expiration=expiration,
                method="GET",
            )
            return url
        except Exception as e:
            error_message = (
                f"Failed to generate signed URL for local development: {e}. "
                "Ensure you have authenticated via `gcloud auth application-default login` and have permissions to impersonate the "
                f"service account specified in SIGNING_SERVICE_ACCOUNT_EMAIL ('{service_account_email}')."
            )
            raise SignedUrlError(error_message, details=str(e)) from e
    
    # In a deployed environment (like Cloud Run), use the IAM API to sign the URL.
    else:
        try:
            credentials, _ = google.auth.default()
            # Refresh credentials to get the access token for signing
            credentials.refresh(google.auth.transport.requests.Request())
            
            storage_client = storage.Client(credentials=credentials)
            bucket = storage_client.bucket(bucket_name)
            blob = bucket.blob(blob_name)

            if not blob.exists():
                raise SignedUrlError("Image not found in GCS bucket.", details={"bucket": bucket_name, "blob": blob_name})

            url = blob.generate_signed_url(
                version="v4",
                expiration=expiration,
                method="GET",
                service_account_email=credentials.service_account_email,
                access_token=credentials.token,
            )
            return url
        except Exception as e:
            error_message = (
                f"Failed to generate signed URL in production: {e}. "
                "Ensure the service account has the 'Service Account Token Creator' role."
            )
            raise SignedUrlError(error_message, details=str(e)) from e


def upload_to_gcs(bucket_name, source_file_name, destination_blob_name):
    """Uploads a file to the bucket and returns its filename and GCS URI."""
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(destination_blob_name)

    blob.upload_from_filename(source_file_name)
    gcs_uri = f"gs://{bucket_name}/{destination_blob_name}"
    print(f"File {source_file_name} uploaded to {gcs_uri}.")
    
    filename = os.path.basename(destination_blob_name)
    
    return filename, gcs_uri


import base64
import uuid
import mimetypes

def upload_base64_to_gcs(bucket_name: str, base64_string: str, desired_blob_name: Optional[str] = None, mime_type: str = "image/png"):
    """
    Decodes a base64 string and uploads it to GCS.

    Args:
        bucket_name: The GCS bucket to upload to.
        base64_string: The base64 encoded image string.
        desired_blob_name: Optional. The desired name for the blob in GCS.
                           If None, a unique name will be generated.
                           This should be the full path within the bucket, e.g., "uploaded-images/my-image.png".
        mime_type: The MIME type of the image (e.g., "image/png", "image/jpeg").

    Returns:
        A tuple of (filename, gcs_uri) of the uploaded file.
    """
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)

    # Decode the base64 string
    try:
        image_bytes = base64.b64decode(base64_string)
    except Exception as e:
        # Consider raising a more specific error or logging
        print(f"Error decoding base64 string: {e}")
        raise ValueError("Invalid base64 string provided.") from e

    if not desired_blob_name:
        file_extension = mimetypes.guess_extension(mime_type) or ".png" # Default to .png if type unknown
        blob_name_without_path = f"{uuid.uuid4()}{file_extension}"
        # Store uploaded base64 images in a specific folder, e.g., "user-uploads/"
        # This path needs to be decided. For now, let's use "vton-inputs/"
        final_blob_name = f"vton-inputs/{blob_name_without_path}"
    else:
        final_blob_name = desired_blob_name
        # Ensure the desired_blob_name is not just a filename but a path
        if "/" not in final_blob_name:
            final_blob_name = f"vton-inputs/{final_blob_name}"


    blob = bucket.blob(final_blob_name)

    try:
        blob.upload_from_string(image_bytes, content_type=mime_type)
    except Exception as e:
        # Consider raising a more specific error or logging
        print(f"Error uploading to GCS: {e}")
        raise IOError(f"Failed to upload image to GCS bucket {bucket_name} at {final_blob_name}.") from e

    gcs_uri = f"gs://{bucket_name}/{final_blob_name}"
    filename = os.path.basename(final_blob_name)
    print(f"Base64 image uploaded to {gcs_uri} with MIME type {mime_type}.")

    return filename, gcs_uri


def get_image_from_gcs(bucket_name, filename):
    """Serves an image from the GCS bucket."""
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(f"generated-images/{filename}")

    try:
        image_data = blob.download_as_bytes()
        return BytesIO(image_data), blob.content_type
    except Exception as e:
        print(f"Error fetching image from GCS: {str(e)}")
        return None, None


import base64
import uuid # For generating unique names for blobs

# TODO: Add error handling for GCS operations (e.g., bucket not found, permission denied)
def upload_base64_to_gcs(bucket_name: str, base64_string: str, desired_blob_name: Optional[str] = None, mime_type: str = "image/png"):
    """Decodes a base64 string and uploads it as an image to GCS."""

    # Decode the base64 string
    try:
        # Ensure the base64 string is correctly padded
        padding = '=' * (4 - (len(base64_string) % 4))
        image_data = base64.b64decode(base64_string + padding)
    except base64.binascii.Error as e:
        print(f"Error decoding base64 string: {e}")
        # Consider raising an exception or returning an error response
        return None, None

    # Create a GCS client
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)

    # Generate a unique blob name if not provided
    if desired_blob_name:
        blob_name = f"generated-images/{desired_blob_name}"
    else:
        blob_name = f"generated-images/{uuid.uuid4()}.png"


    blob = bucket.blob(blob_name)

    # Upload the image data
    try:
        blob.upload_from_string(image_data, content_type=mime_type)
        gcs_uri = f"gs://{bucket_name}/{blob_name}"
        print(f"Image uploaded to {gcs_uri}")

        # Return the filename and GCS URI (or other relevant info)
        return os.path.basename(blob_name), gcs_uri
    except Exception as e:
        print(f"Error uploading image to GCS: {e}")
        # Consider raising an exception or returning an error response
        return None, None
