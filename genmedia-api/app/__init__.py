import os
from functools import wraps
from flask import Flask, request, jsonify, send_file
from io import BytesIO
from google.cloud import storage
from agent import invoke_agent
from .image_generation import generate_image_flash, generate_image_imagen, IMAGEN_MODELS, VertexAIError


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

        results = []
        try:
            if model == 'flash':
                image_filename, gcs_uri = generate_image_flash(prompt, bucket_name)
                if image_filename:
                    results.append({
                        "image_url": f"/images/{image_filename}",
                        "gcs_uri": gcs_uri
                    })
            elif model in IMAGEN_MODELS:
                number_of_images = data.get('number_of_images', 1)
                aspect_ratio = data.get('aspect_ratio', '1:1')
                negative_prompt = data.get('negative_prompt', '')
                person_generation = data.get('person_generation', 'allow_adult')
                safety_filter_level = data.get('safety_filter_level', 'block_medium_and_above')
                add_watermark = data.get('add_watermark', True)
                output_mime_type = data.get('output_mime_type', 'image/png')
                seed = data.get('seed')

                image_data_list = generate_image_imagen(
                    prompt=prompt,
                    bucket_name=bucket_name,
                    model=model,
                    number_of_images=number_of_images,
                    aspect_ratio=aspect_ratio,
                    negative_prompt=negative_prompt,
                    person_generation=person_generation,
                    safety_filter_level=safety_filter_level,
                    add_watermark=add_watermark,
                    output_mime_type=output_mime_type,
                    seed=seed
                )
                for image_filename, gcs_uri in image_data_list:
                    results.append({
                        "image_url": f"/images/{image_filename}",
                        "gcs_uri": gcs_uri
                    })
            else:
                valid_models = ['flash'] + list(IMAGEN_MODELS.keys())
                return jsonify({"error": f"Invalid model specified. Use one of {valid_models}"}), 400
        except ValueError as e:
            return jsonify({"error": str(e)}), 400
        except VertexAIError as e:
            return jsonify({"vertex-api-error": e.details}), 500
        except Exception as e:
            app.logger.error(f"Error generating image: {str(e)}")
            return jsonify({"error": "Failed to generate image"}), 500

        if results:
            return jsonify({"generated_images": results}), 200
        else:
            return jsonify({"error": "Failed to generate image"}), 500

    return app
