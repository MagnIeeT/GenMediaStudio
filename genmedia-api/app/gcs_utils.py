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
    """Generates a v4 signed URL for a blob, using impersonation for local dev."""
    
    service_account_email = os.environ.get("SIGNING_SERVICE_ACCOUNT_EMAIL")

    # For local development, use impersonated credentials to sign the URL.
    # In a deployed environment (like Cloud Run), the default service account credentials are used.
    if service_account_email:
        print(f"Attempting to impersonate service account '{service_account_email}' for signing URL.")
        # Get the user's default credentials from gcloud login
        source_credentials, _ = google.auth.default()
        
        # Create credentials impersonating the target service account
        signing_credentials = ImpersonatedCredentials(
            source_credentials=source_credentials,
            target_principal=service_account_email,
            target_scopes=["https://www.googleapis.com/auth/devstorage.read_only"], # Only need read for GET
        )
        storage_client = storage.Client(credentials=signing_credentials)
    else:
        # In a deployed environment, the default client uses the attached service account
        storage_client = storage.Client()

    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(blob_name)

    if not blob.exists():
        raise SignedUrlError("Image not found in GCS bucket.", details={"bucket": bucket_name, "blob": blob_name})

    expiration = datetime.timedelta(minutes=15)

    try:
        # The blob object was created from the (potentially impersonated) client,
        # so it will use the correct credentials for signing.
        url = blob.generate_signed_url(
            version="v4",
            expiration=expiration,
            method="GET",
        )
        return url
    except Exception as e:
        error_message = (
            "Failed to generate signed URL. If running locally, ensure you have authenticated via "
            "`gcloud auth application-default login` and have permissions to impersonate the "
            f"service account specified in SIGNING_SERVICE_ACCOUNT_EMAIL ('{service_account_email}'). "
            "Your user account needs the 'Service Account Token Creator' role on the target service account."
        )
        raise SignedUrlError(error_message, details=str(e)) from e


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
