
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

from app import create_app


# --- Debugging Step ---
# Print the environment variables to verify they are loaded.
print("--- Loading environment variables ---")
project_id = os.getenv("PROJECT_ID")
location = os.getenv("LOCATION")
bucket_name = os.getenv("GCS_BUCKET_NAME")

print(f"PROJECT_ID: {project_id}")
print(f"LOCATION: {location}")
print(f"GCS_BUCKET_NAME: {bucket_name}")
print("------------------------------------")
# --- End Debugging Step ---


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5001)
