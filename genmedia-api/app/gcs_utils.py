import os
from google.cloud import storage
from io import BytesIO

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
