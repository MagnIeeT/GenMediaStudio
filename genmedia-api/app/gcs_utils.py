import os
from google.cloud import storage
from io import BytesIO
import datetime

import os
from google.cloud import storage
from io import BytesIO
import datetime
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
