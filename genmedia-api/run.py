
from dotenv import load_dotenv
import os
from flask import request, jsonify
from app import create_app
from fastmcp import FastMCP
from app.image_generation import generate_image_imagen
from app.gcs_utils import get_image_from_gcs

# Load environment variables from .env file
load_dotenv()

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
mcp = FastMCP(name="GenMediaAPI")

# Register tools
mcp.tool(generate_image_imagen)
mcp.tool(get_image_from_gcs)


@app.route('/mcp', methods=['POST'])
def handle_mcp_request():
    response = mcp.handle_request(request.json)
    return jsonify(response)

if __name__ == "__main__":
    app.run(debug=True, port=5001)
