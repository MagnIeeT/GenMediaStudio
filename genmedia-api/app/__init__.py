import os
from functools import wraps
from flask import Flask, request, jsonify, send_file
from io import BytesIO
from google.cloud import storage
from .agent import invoke_agent
from .image_generation import generate_image_flash, generate_image_imagen

def require_json(f):
    """A decorator to ensure the request contains JSON."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        kwargs['data'] = request.get_json()
        return f(*args, **kwargs)
    return decorated_function

def create_app():
    app = Flask(__name__)

    @app.route('/')
    def home():
        return "Welcome to the GenMedia API!"

    @app.route('/images/<path:filename>')
    def get_image(filename):
        """Serves an image from the GCS bucket."""
        bucket_name = os.environ.get("GCS_BUCKET_NAME")
        storage_client = storage.Client()
        bucket = storage_client.bucket(bucket_name)
        blob = bucket.blob(f"generated-images/{filename}")

        try:
            image_data = blob.download_as_bytes()
            return send_file(BytesIO(image_data), mimetype=blob.content_type)
        except Exception as e:
            app.logger.error(f"Error fetching image from GCS: {str(e)}")
            return jsonify({"error": "Image not found"}), 404

    @app.route('/interact', methods=['POST'])
    @require_json
    def interact_with_agent(data=None):
        if not data or 'query' not in data:
            return jsonify({"error": "Missing 'query' in request data"}), 400
        try:
            agent_response = invoke_agent(data)
            return jsonify(agent_response), 200
        except Exception as e:
            app.logger.error(f"Error interacting with ADK agent: {str(e)}")
            return jsonify({"error": "Failed to process request with ADK agent", "details": str(e)}), 500

    @app.route('/generate-image', methods=['POST'])
    @require_json
    def generate_image(data=None):
        prompt = data.get('prompt')
        model = data.get('model')
        bucket_name = os.environ.get("GCS_BUCKET_NAME")

        if not all([prompt, model, bucket_name]):
            return jsonify({"error": "Missing 'prompt', 'model', or GCS_BUCKET_NAME not set"}), 400

        if model == 'flash':
            image_filename, gcs_uri = generate_image_flash(prompt, bucket_name)
        elif model == 'imagen':
            image_filename, gcs_uri = generate_image_imagen(prompt, bucket_name)
        else:
            return jsonify({"error": "Invalid model specified. Use 'flash' or 'imagen'."}), 400

        if image_filename:
            # Return both the proxied URL and the GCS URI
            image_url = f"/images/{image_filename}"
            return jsonify({
                "image_url": image_url,
                "gcs_uri": gcs_uri
            }), 200
        else:
            return jsonify({"error": "Failed to generate image"}), 500

    return app