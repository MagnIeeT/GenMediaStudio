
import json
import os
from app import create_app
from dotenv import load_dotenv

# Load environment variables from .env file
# This is important if app creation or model definition depends on them.
dotenv_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(dotenv_path=dotenv_path)

# Set default environment variables if they are not loaded,
# to prevent errors during schema generation.
if not os.getenv("GCS_BUCKET_NAME"):
    os.environ["GCS_BUCKET_NAME"] = "your-gcs-bucket-name"
if not os.getenv("GCP_PROJECT_ID"):
    os.environ["GCP_PROJECT_ID"] = "your-gcp-project-id"
if not os.getenv("GCP_LOCATION"):
    os.environ["GCP_LOCATION"] = "your-gcp-location"

# Create the FastAPI app instance
app = create_app()

# Generate the OpenAPI schema from the app
openapi_schema = app.openapi()

# Define the output path for the swagger file
output_path = os.path.join(os.path.dirname(__file__), 'swagger.json')

# Write the schema to the swagger.json file
with open(output_path, 'w') as f:
    json.dump(openapi_schema, f, indent=2)

print(f"Swagger documentation has been generated at: {output_path}")
