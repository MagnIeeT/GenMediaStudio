import os
from google.cloud import storage
from io import BytesIO
import datetime
from typing import Optional
from .utils import SignedUrlError
import google.auth
from google.auth.impersonated_credentials import Credentials as ImpersonatedCredentials
import base64
import uuid
import mimetypes


def generate_signed_url(bucket_name, blob_name):
    """Generates a v4 signed URL for a blob, handling both local and prod environments."""

    print(f"Attempting to generate signed URL for gs://{bucket_name}/{blob_name}")
    service_account_email = os.environ.get("SIGNING_SERVICE_ACCOUNT_EMAIL")
    expiration = datetime.timedelta(minutes=15)

    # For local development, use impersonated credentials to sign the URL.
    if service_account_email:
        print(
            f"Attempting to impersonate service account '{service_account_email}' for signing URL."
        )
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
                raise SignedUrlError(
                    "Image not found in GCS bucket.",
                    details={"bucket": bucket_name, "blob": blob_name},
                )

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
                raise SignedUrlError(
                    "Image not found in GCS bucket.",
                    details={"bucket": bucket_name, "blob": blob_name},
                )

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


def upload_base64_to_gcs(
    bucket_name: str,
    base64_string: str,
    default_folder: str,
    desired_blob_name: Optional[str] = None,
    mime_type: str = "image/png",
):
    """
    Decodes a base64 string and uploads it to GCS.

    Args:
        bucket_name: The GCS bucket to upload to.
        base64_string: The base64 encoded image string.
        default_folder: The default GCS folder to use if not in desired_blob_name.
        desired_blob_name: Optional. The desired name for the blob in GCS.
                           If None, a unique name will be generated within the default_folder.
                           If provided and it's a full path, it's used directly.
                           If provided and it's just a filename, it's prepended with default_folder.
        mime_type: The MIME type of the image (e.g., "image/png", "image/jpeg").

    Returns:
        A tuple of (filename, gcs_uri) of the uploaded file.
    """
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)

    try:
        image_bytes = base64.b64decode(base64_string)
    except Exception as e:
        print(f"Error decoding base64 string: {e}")
        raise ValueError("Invalid base64 string provided.") from e

    if not desired_blob_name:
        file_extension = mimetypes.guess_extension(mime_type) or ".png"
        blob_name_without_path = f"{uuid.uuid4()}{file_extension}"
        final_blob_name = f"{default_folder.strip('/')}/{blob_name_without_path}"
    else:
        if "/" not in desired_blob_name:  # Only a filename, prepend default folder
            final_blob_name = f"{default_folder.strip('/')}/{desired_blob_name}"
        else:  # Full path provided
            final_blob_name = desired_blob_name

    blob = bucket.blob(final_blob_name)

    try:
        blob.upload_from_string(image_bytes, content_type=mime_type)
    except Exception as e:
        print(f"Error uploading to GCS: {e}")
        raise IOError(
            f"Failed to upload image to GCS bucket {bucket_name} at {final_blob_name}."
        ) from e

    gcs_uri = f"gs://{bucket_name}/{final_blob_name}"
    filename = os.path.basename(final_blob_name)
    print(f"Base64 image uploaded to {gcs_uri} with MIME type {mime_type}.")

    return filename, gcs_uri


def copy_gcs_object_and_get_new_uri(
    source_bucket_name: str,
    source_blob_name: str,
    dest_bucket_name: str,
    dest_folder: str,
    new_filename_stem: Optional[str] = None,
) -> tuple[str, str]:
    """
    Copies a GCS object to a new location (potentially different bucket/folder)
    and returns the GCS URI and filename of the new object.

    Args:
        source_bucket_name: Name of the source GCS bucket.
        source_blob_name: Path of the source object within its bucket.
        dest_bucket_name: Name of the destination GCS bucket.
        dest_folder: Destination folder path within the destination bucket.
        new_filename_stem: Optional. If provided, used as the start of the new filename.
                           A UUID and extension will be appended. If None, a full UUID is used.

    Returns:
        A tuple (new_gcs_uri, new_filename).

    Raises:
        IOError: If the copy operation fails.
        ValueError: If source blob does not exist.
    """
    storage_client = storage.Client()
    source_bucket = storage_client.bucket(source_bucket_name)
    source_blob = source_bucket.blob(source_blob_name)

    if not source_blob.exists():
        raise ValueError(
            f"Source blob gs://{source_bucket_name}/{source_blob_name} does not exist."
        )

    original_extension = "".join(os.path.splitext(source_blob.name)[1:])
    if new_filename_stem:
        new_filename_without_ext = f"{new_filename_stem}-{uuid.uuid4()}"
    else:
        new_filename_without_ext = str(uuid.uuid4())

    new_filename = f"{new_filename_without_ext}{original_extension}"
    dest_blob_name = f"{dest_folder.strip('/')}/{new_filename}"

    dest_bucket = storage_client.bucket(dest_bucket_name)
    new_blob = dest_bucket.blob(dest_blob_name)

    try:
        # Rewrite allows copying across locations and storage classes, more robust than copy_blob
        token, bytes_rewritten, total_bytes = new_blob.rewrite(source_blob)
        while token is not None:
            token, bytes_rewritten, total_bytes = new_blob.rewrite(
                source_blob, token=token
            )

        # Or, for same-location, same-storage-class copy:
        # new_blob = source_bucket.copy_blob(source_blob, dest_bucket, dest_blob_name)

        if not new_blob.exists():  # Verify copy
            raise IOError(
                f"Failed to verify copy of GCS object to gs://{dest_bucket_name}/{dest_blob_name}"
            )

    except Exception as e:
        print(f"Error copying GCS object: {e}")
        raise IOError(
            f"Failed to copy GCS object from gs://{source_bucket_name}/{source_blob_name} to gs://{dest_bucket_name}/{dest_blob_name}."
        ) from e

    new_gcs_uri = f"gs://{dest_bucket_name}/{dest_blob_name}"
    print(f"Copied GCS object to {new_gcs_uri}")
    return new_gcs_uri, new_filename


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


def generate_public_url(bucket_name: str, blob_name: str) -> str:
    """
    Generates a public URL for a GCS object.
    Note: This assumes the object is publicly accessible.
    """
    return f"https://storage.googleapis.com/{bucket_name}/{blob_name}"
