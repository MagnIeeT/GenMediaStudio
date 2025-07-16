# GenMedia API

This document provides instructions on how to interact with the GenMedia API endpoints.

## Developer Setup

To get started with the GenMedia API, follow these steps:

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/pauldatta/GenMediaStudio.git
    cd GenMediaStudio/genmedia-api
    ```

2.  **Create and activate a Python virtual environment:**

    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install the required Python packages:**

    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure your environment variables:**

    - Copy the example `.env.example` file to a new `.env` file:
      ```bash
      cp .env.example .env
      ```
    - Edit the `.env` file with your specific Google Cloud project details and other settings.

5.  **Install E2E testing dependencies:**
    - Navigate to the `genmedia-api` directory and install the required npm packages:
      ```bash
      npm install
      ```

## Prerequisites

Make sure the FastAPI server is running. You can start it with the following command from the `genmedia-api` directory:

```bash
python run.py
```

The API will be available at `http://127.0.0.1:5001`.

---

## Endpoints

### Generate an Image

This endpoint generates an image based on a text prompt using the Imagen models.

- **URL**: `/generate-image`
- **Method**: `POST`
- **Headers**: `Content-Type: application/json`
- **Body**:
  ```json
  {
    "prompt": "Your text prompt for the image",
    "model": "imagen4",
    "number_of_images": 1,
    "aspect_ratio": "1:1",
    "negative_prompt": "",
    "person_generation": "allow_adult",
    "safety_filter_level": "block_medium_and_above",
    "add_watermark": true,
    "output_mime_type": "image/png",
    "seed": null
  }
  ```
  - `prompt` (string, required): The description of the image you want to generate. The maximum prompt length is 480 tokens.
  - `model` (string, required): The model to use. Can be `imagen4`, `imagen4-ultra`, or `imagen-fast`.
  - `number_of_images` (integer, optional): The number of images to generate. Defaults to 1. The maximum number of images per request is 4.
  - `aspect_ratio` (string, optional): The aspect ratio of the generated image. Supported values are `1:1`, `3:4`, `4:3`, `9:16`, and `16:9`. Defaults to `1:1`.
  - `negative_prompt` (string, optional): A prompt to specify what you don't want in the image. Defaults to an empty string.
  - `person_generation` (string, optional): Specifies how to handle person generation. Supported values are `dont_allow`, `allow_adult`, `allow_all`. Defaults to `allow_adult`.
  - `safety_filter_level` (string, optional): The safety filter level. Supported values are `block_low_and_above`, `block_medium_and_above`, `block_only_high`, `block_none`. Defaults to `block_medium_and_above`.
  - `add_watermark` (boolean, optional): Whether to add a watermark to the generated image. Defaults to `true`.
  - `output_mime_type` (string, optional): The output MIME type of the generated image. Supported values are `image/png` and `image/jpeg`. Defaults to `image/png`.
  - `seed` (integer, optional): The random seed for image generation. This isn't available when `add_watermark` is set to `true`.

---

### Virtual Try-On (VTON)

This endpoint performs a virtual try-on by applying a product image to a person's image.

- **URL**: `/virtual-try-on`
- **Method**: `POST`
- **Headers**: `Content-Type: application/json`
- **Body**:

  ```json
  {
    "person_image": {
      "base64": "<base64_encoded_person_image_string>",
      "mime_type": "image/jpeg"
    },
    "product_image": {
      "gcs_uri": "gs://your-bucket/path/to/product_image.png",
      "mime_type": "image/png"
    },
    "sample_count": 1,
    "base_steps": 32,
    "seed": null,
    "safety_setting": "block_medium_and_above",
    "person_generation": "allow_adult",
    "add_watermark": true
  }
  ```

  - `person_image` (object, required): Image of the person/model.
    - `base64` (string, optional): Base64 encoded string of the person's image.
    - `gcs_uri` (string, optional): GCS URI of an existing person's image (e.g., `gs://bucket/person.jpg`).
    - `mime_type` (string, required if `base64` is provided, otherwise optional, defaults to `image/png`): MIME type of the person's image (e.g., `image/png`, `image/jpeg`, `image/webp`).
    - _Note: Either `base64` or `gcs_uri` must be provided for `person_image`._
  - `product_image` (object, required): Image of the product.
    - `base64` (string, optional): Base64 encoded string of the product's image.
    - `gcs_uri` (string, optional): GCS URI of an existing product's image (e.g., `gs://bucket/product.webp`).
    - `mime_type` (string, required if `base64` is provided, otherwise optional, defaults to `image/png`): MIME type of the product's image.
    - _Note: Either `base64` or `gcs_uri` must be provided for `product_image`._
  - `sample_count` (integer, optional): Number of VTON images to generate. Defaults to 1. Range: 1-4.
  - `base_steps` (integer, optional): Controls image generation quality vs. latency. Higher steps trade off quality with latency. Default is 32. Must be greater than 0.
  - `seed` (integer, optional): Random seed for image generation. Not available when `add_watermark` is set to `true`.
  - `safety_setting` (string, optional): Safety filter level. Supported values are `block_low_and_above`, `block_medium_and_above`, `block_only_high`, `block_none`. Defaults to `block_medium_and_above`.
  - `person_generation` (string, optional): Specifies how to handle person generation. Supported values are `dont_allow`, `allow_adult`, `allow_all`. Defaults to `allow_adult`.
  - `add_watermark` (boolean, optional): Whether to add a Google watermark to the generated image. Defaults to `true`.

- **Success Response (200 OK)**:
  ```json
  {
    "original_person_image": {
      "gcs_uri": "gs://your-bucket/vton-inputs/uploaded_person_image.jpg",
      "signed_url": "https://storage.googleapis.com/..."
    },
    "original_product_image": {
      "gcs_uri": "gs://your-bucket/path/to/product_image.png",
      "signed_url": "https://storage.googleapis.com/..."
    },
    "generated_images": [
      {
        "gcs_uri": "gs://your-bucket/vton-generated-images/generated_vton_image_1.png",
        "signed_url": "https://storage.googleapis.com/..."
      }
      // ... more images if sample_count > 1
    ]
  }
  ```
  - `original_person_image` (object, optional): Details of the person image if it was uploaded via base64 during the request. Includes `gcs_uri` and `signed_url`.
  - `original_product_image` (object, optional): Details of the product image if it was uploaded via base64 during the request. Includes `gcs_uri` and `signed_url`.
  - `generated_images` (list of objects): Each object contains the `gcs_uri` and a temporary `signed_url` for a generated VTON image.

---

### Brand Kit APIs

The Brand Kit APIs allow you to manage brand kits, which include colors, logos, and fonts, scoped to a specific team.

#### Create a Brand Kit

- **URL**: `/brand-kits/team/{team_id}`
- **Method**: `POST`
- **Body**:
  ```json
  {
    "name": "Brand Kit 1",
    "colors": {
      "primary_color": "#dce0d9",
      "secondary_color": "#fbf6ef",
      "accent_color": "#ead7c3"
    },
    "logo_set": {
      "primary_logo": "https://example.com/logo.png",
      "secondary_logo": "https://example.com/logo_secondary.png"
    },
    "font_family": "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap",
    "web_source": "https://www.giva.com"
  }
  ```

#### Get a Brand Kit

- **URL**: `/brand-kits/{brand_kit_id}/team/{team_id}`
- **Method**: `GET`

#### Get All Brand Kits for a Team

- **URL**: `/brand-kits/team/{team_id}`
- **Method**: `GET`

#### Update a Brand Kit

- **URL**: `/brand-kits/{brand_kit_id}/team/{team_id}`
- **Method**: `PUT`
- **Body**: (Same as the create request)

#### Delete a Brand Kit

- **URL**: `/brand-kits/{brand_kit_id}/team/{team_id}`
- **Method**: `DELETE`

---

### Virtual Try-On (VTON)

These endpoints allow for the generation and persistence of Virtual Try-On images and custom VTO models.

#### Generate a VTON Image

- **URL**: `/virtual-try-on`
- **Method**: `POST`
- **Body**: See the detailed body parameters in the section above.

#### Save a VTON Result

- **URL**: `/virtual-try-on/save/team/{team_id}`
- **Method**: `POST`
- **Body**:
  ```json
  {
    "name": "My Custom VTON Look",
    "generated_image_uri": "gs://...",
    "person_image_uri": "gs://...",
    "product_image_uri": "gs://...",
    "original_generation_params": {}
  }
  ```

#### Get All Saved VTON Results

- **URL**: `/virtual-try-on/team/{team_id}`
- **Method**: `GET`

### VTO Models

These endpoints allow for saving and retrieving custom-generated VTO (Virtual Try-On) model images.

#### Save a VTO Model Image

Persists a selected VTO model image with associated metadata.

-   **URL**: `/models/save/team/{team_id}`
-   **Method**: `POST`
-   **Headers**: `Content-Type: application/json`
-   **Body**:
    ```json
    {
      "name": "VTO Tall Blonde Model",
      "prompt": "A tall woman with blonde hair, standing straight on a neutral grey background, looking forward",
      "image": {
        "gcs_uri": "gs://your-bucket/model-images/generated/vto_model_12345.png"
      },
      "aspect_ratio": "9:16"
    }
    ```
-   **Success Response (200 OK)**:
    ```json
    {
      "success": true,
      "payload": {
        "id": "..."
      }
    }
    ```
-   **cURL Example**:
    ```bash
    # Replace {TEAM_ID} with a valid team identifier
    # Save the JSON body to a file (e.g., save_model.json)
    # {
    #   "name": "VTO Tall Blonde Model",
    #   "prompt": "A tall woman with blonde hair, standing straight on a neutral grey background, looking forward",
    #   "image": {
    #     "gcs_uri": "gs://your-bucket/model-images/generated/vto_model_12345.png"
    #   },
    #   "aspect_ratio": "9:16"
    # }
    curl -X POST "http://127.0.0.1:5001/models/save/team/{TEAM_ID}" \
    -H "Content-Type: application/json" \
    -d @save_model.json
    ```

#### Get All Saved VTO Models

Retrieves a list of all VTO models previously saved by the user for a specific team.

-   **URL**: `/models/team/{team_id}`
-   **Method**: `GET`
-   **Success Response (200 OK)**:
    ```json
    {
      "models": [
        {
          "id": "model-uuid-12345",
          "name": "VTO Tall Blonde Model",
          "prompt": "A tall woman with blonde hair...",
          "image": {
            "gcs_uri": "gs://your-bucket/model-images/generated/vto_model_12345.png",
            "signed_url": "https://storage.googleapis.com/..."
          },
          "aspect_ratio": "9:16",
          "created_at": "2023-10-26T10:30:00Z"
        }
      ]
    }
    ```
- **cURL Example**:
    ```bash
    # Replace {TEAM_ID} with a valid team identifier
    curl -X GET "http://127.0.0.1:5001/models/team/{TEAM_ID}"
    ```

---

### Media Merge

These endpoints allow for merging and stitching video and audio files.

#### Merge Video with Audio/Music

- **URL**: `/media-merge/team/{team_id}`
- **Method**: `POST`
- **Body**:
  ```json
  {
    "video_gcs_uri": "gs://your-bucket/path/to/video.mp4",
    "audio_gcs_uri": "gs://your-bucket/path/to/narration.mp3",
    "music_gcs_uri": "gs://your-bucket/path/to/music.wav"
  }
  ```
  - `video_gcs_uri` (string, required): The GCS URI of the primary video file.
  - `audio_gcs_uri` (string, optional): The GCS URI of the audio track (e.g., narration).
  - `music_gcs_uri` (string, optional): The GCS URI of the music track.

#### Stitch Videos Together

- **URL**: `/media-merge/stitch/team/{team_id}`
- **Method**: `POST`
- **Body**:
  ```json
  {
    "video_gcs_uris": [
      "gs://your-bucket/path/to/video1.mp4",
      "gs://your-bucket/path/to/video2.mp4"
    ],
    "transition": "crossfade",
    "transition_duration": 1.5
  }
  ```
  - `video_gcs_uris` (list of strings, required): A list of at least two GCS URIs for the videos to stitch.
  - `transition` (string, optional): The transition effect to use. Currently, only `crossfade` is supported.
  - `transition_duration` (float, optional): The duration of the transition in seconds. Defaults to `1.0`.

---

### Product Photoshoot

These endpoints allow for the generation and persistence of product photoshoot images.

#### Suggest a Product Photoshoot Prompt

- **URL**: `/product-photoshoot/suggest-prompt`
- **Method**: `POST`
- **Body**: See the original documentation.

#### Generate a Product Photoshoot Image

- **URL**: `/product-photoshoot/generate-image`
- **Method**: `POST`
- **Body**: See the original documentation.

#### Save a Product Photoshoot Result

- **URL**: `/product-photoshoot/save/team/{team_id}`
- **Method**: `POST`
- **Body**:
  ```json
  {
    "name": "Luxury Watch on Marble",
    "generated_image_uri": "gs://...",
    "input_product_image_uri": "gs://...",
    "prompt_used": "A sleek black marble surface...",
    "aspect_ratio": "1:1",
    "output_mime_type": "image/png"
  }
  ```

#### Get All Saved Product Photoshoots

- **URL**: `/product-photoshoot/team/{team_id}`
- **Method**: `GET`

---

### Product Recontextualization

These endpoints allow for the generation and persistence of product recontextualization images.

#### Generate a Product Recontextualization Image

- **URL**: `/product-recontext`
- **Method**: `POST`
- **Body**: See the original documentation.

#### Save a Product Recontextualization Result

- **URL**: `/product-recontext/save/team/{team_id}`
- **Method**: `POST`
- **Body**:
  ```json
  {
    "name": "Coffee Mug in Cafe",
    "generated_image_uri": "gs://...",
    "input_product_images_uris": ["gs://..."],
    "prompt": "A cozy cafe setting...",
    "product_description": "A sleek, silver smart coffee mug.",
    "enhance_prompt": true,
    "base_steps": 32,
    "sample_count": 1,
    "seed": 12345,
    "safety_setting": "block_medium_and_above",
    "person_generation": "allow_adult",
    "add_watermark": true
  }
  ```

#### Get All Saved Product Recontextualization Results

- **URL**: `/product-recontext/team/{team_id}`
- **Method**: `GET`

---

### Video Generation

This set of endpoints allows you to create video generations using Google's Veo models, check the status of a generation job, and list all jobs for a specific team. All video generation jobs are scoped to a `team_id`.

#### 1. Create a Video Generation Job

Starts an asynchronous job to generate a video for a given team. This can be a text-to-video or an image-to-video job.

- **URL**: `/video-generation/team/{team_id}`
- **Method**: `POST`
- **Body**:

  ```json
  {
    "prompt": "A cinematic shot of a robot DJing in a futuristic city.",
    "model": "veo-3.0-generate-preview",
    "aspect_ratio": "16:9",
    "duration_seconds": 8,
    "person_generation": "allow_all",
    "generate_audio": true,
    "input_image_base64": null,
    "input_image_gcs_uri": null,
    "input_image_mime_type": null
  }
  ```

  - `prompt` (string, required): A description of the video to generate.
  - `model` (string, optional): The model to use. Defaults to `veo-3.0-generate-preview`.
    - `veo-3.0-generate-preview`: Standard model with audio generation support.
    - `veo-2.0-generate-001`: Alternative model that does **not** support audio generation.
  - `aspect_ratio` (string, optional): The aspect ratio for the output video. Defaults to `16:9`.
  - `duration_seconds` (integer, optional): The desired duration of the video in seconds. Defaults to 8.
  - `person_generation` (string, optional): Controls how people are generated. Defaults to `allow_all`.
  - `generate_audio` (boolean, optional): Whether to generate audio for the video. Defaults to `true`. This is automatically set to `false` if using the `veo-2.0-generate-001` model or performing an image-to-video generation.
  - `input_image_base64` (string, optional): A base64-encoded string of the input image for image-to-video generation. If provided, the `veo-2.0-generate-001` model is used automatically.
  - `input_image_gcs_uri` (string, optional): A GCS URI (`gs://...`) of the input image for image-to-video generation. If both `input_image_gcs_uri` and `input_image_base64` are provided, the GCS URI will be used.
  - `input_image_mime_type` (string, optional): The MIME type of the image (e.g., `image/png`, `image/jpeg`). **Required** if either `input_image_base64` or `input_image_gcs_uri` is provided.

- **Success Response (200 OK)**:
  The response will contain the job object with a status of `processing`.

  ```json
  {
    "id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
    "prompt": "A cinematic shot of a robot DJing...",
    "operation_id": "projects/.../locations/global/operations/123456789",
    "output_gcs_bucket": "gs://your-bucket/video-generation",
    "output_uri": null,
    "status": "processing",
    "created_at": "2025-07-15T12:00:00.000Z",
    "updated_at": "2025-07-15T12:00:00.000Z",
    "signed_url": null
  }
  ```

- **cURL Examples**:
  It is recommended to save the JSON body to a file (e.g., `payload.json`) and use `-d @payload.json`.

  **Text-to-Video (Veo 2):**

  ```bash
  # payload_veo2.json
  # {
  #   "prompt": "A futuristic cityscape with flying cars and neon signs, cyberpunk style",
  #   "model": "veo-2.0-generate-001"
  # }

  curl -X POST "http://127.0.0.1:5001/video-generation/team/{TEAM_ID}" \
  -H "Content-Type: application/json" \
  -d @payload_veo2.json
  ```

  **Image-to-Video (with Base64):**

  ```bash
  # payload_img2vid_base64.json
  # {
  #   "prompt": "Make this static image of a car drive through a rainy city street at night",
  #   "input_image_base64": "iVBORw0KGgoAAA...",
  #   "input_image_mime_type": "image/png"
  # }

  curl -X POST "http://127.0.0.1:5001/video-generation/team/{TEAM_ID}" \
  -H "Content-Type: application/json" \
  -d @payload_img2vid_base64.json
  ```

  **Image-to-Video (with GCS URI):**

  ```bash
  # payload_img2vid_gcs.json
  # {
  #   "prompt": "Make this static image of a car drive through a rainy city street at night",
  #   "input_image_gcs_uri": "gs://your-bucket/path/to/your-image.png",
  #   "input_image_mime_type": "image/png"
  # }

  curl -X POST "http://127.0.0.1:5001/video-generation/team/{TEAM_ID}" \
  -H "Content-Type: application/json" \
  -d @payload_img2vid_gcs.json
  ```

#### 2. Get Job Status

Retrieves the status of a specific video generation job for a team. If the job is still processing, its status will be checked and updated. Once the job is complete, the response will include the GCS URI of the output video and a temporary signed URL for direct access.

- **URL**: `/video-generation/{job_id}/team/{team_id}`
- **Method**: `GET`
- **Success Response (200 OK - Completed)**:

  ```json
  {
    "id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
    "prompt": "A cinematic shot of a robot DJing...",
    "operation_id": "projects/.../locations/global/operations/123456789",
    "output_gcs_bucket": "gs://your-bucket/video-generation",
    "output_uri": "gs://your-bucket/video-generation/output-video.mp4",
    "status": "completed",
    "created_at": "2025-07-15T12:00:00.000Z",
    "updated_at": "2025-07-15T12:05:00.000Z",
    "signed_url": "https://storage.googleapis.com/..."
  }
  ```

- **cURL Command**:
  ```bash
  # Replace {JOB_ID} and {TEAM_ID} with actual IDs
  curl -X GET "http://127.0.0.1:5001/video-generation/{JOB_ID}/team/{TEAM_ID}"
  ```

#### 3. List All Video Jobs for a Team

Retrieves a list of all video generation jobs for a specific team. This endpoint automatically checks and updates the status of any jobs that are currently `processing`.

- **URL**: `/video-generation/team/{team_id}`
- **Method**: `GET`
- **cURL Command**:
  ```bash
  # Replace {TEAM_ID} with a valid team identifier
  curl -X GET "http://127.0.0.1:5001/video-generation/team/{TEAM_ID}"
  ```

---

### Generate TTS Audio

This endpoint generates audio from text using a Text-to-Speech (TTS) model.

- **URL**: `/generate-tts-audio`
- **Method**: `POST`
- **Headers**: `Content-Type: application/json`
- **Body**:

  ```json
  {
    "text": "Hello, this is a test of the text to speech API.",
    "style": "a friendly and cheerful voice",
    "voice_name": "Zephyr"
  }
  ```

  - `text` (string, required): The text to be converted to speech.
  - `style` (string, required): A description of the desired voice style (e.g., "a professional and clear voice", "an enthusiastic and upbeat voice").
  - `voice_name` (string, optional): The name of the prebuilt voice to use. Defaults to `Zephyr`.

- **Success Response (200 OK)**:

  ```json
  {
    "audio_url": "/audio/your-generated-audio-filename.wav",
    "gcs_uri": "gs://your-bucket/generated-audio/your-generated-audio-filename.wav",
    "signed_url": "https://storage.googleapis.com/your-bucket/generated-audio/your-generated-audio-filename.wav"
  }
  ```

  - `audio_url` (string): A relative URL to retrieve a new signed URL for the audio file.
  - `gcs_uri` (string): The GCS URI of the generated audio file.
  - `signed_url` (string): A public URL to directly access the audio file. Note: For this to work, the GCS bucket must be configured for public access.

- **cURL Example**:
  ```bash
  curl -X POST "http://127.0.0.1:5001/generate-tts-audio" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Welcome to GenMedia Studio, your suite for creative content generation.",
    "style": "a warm and inviting voice",
    "voice_name": "Zephyr"
  }'
  ```

---

## MCP Integration

The GenMedia API can be accessed via the MCP (Multi-Capability Protocol) server, which is ideal for agent-based clients.

### Available Tools

- `generate_image`
- `get_image_url`
- `virtual_try_on`
- `suggest_product_photoshoot_prompt`
- `generate_product_photoshoot_image`
- `extract_brand_info_from_url`

### MCP Client Configuration

To connect to the MCP server, you can configure your MCP client with the following settings. Please ensure that the paths are correct for your environment and that you are using the Python executable from your virtual environment.

```json
{
  "mcpServers": {
    "genmediaApiServer": {
      "httpUrl": "http://127.0.0.1:5001/mcp-server/mcp",
      "command": "./venv/bin/python",
      "args": ["run.py"],
      "cwd": "genmedia-api",
      "env": {
        "PYTHONPATH": "."
      }
    }
  }
}
```

This will automatically expose all the API endpoints as tools to a client like Gemini CLI or Claude Code.

### Testing the MCP Server

A comprehensive test client for the MCP server is available in `testmcp_client.py`. It's designed to verify the end-to-end functionality of all major tools in a logical sequence.

To use it, first ensure the API server is running:

```bash
python run.py
```

Then, in a separate terminal, run the test client:

```bash
# Make sure your virtual environment is activated
python testmcp_client.py
```

The script will:

1.  Connect to the MCP server and list the available tools.
2.  Call `generate_image` to create a "person" and a "product" image.
3.  Call `get_image_url` to fetch a fresh URL for one of the images.
4.  Call `virtual_try_on` using the two generated images.
5.  Call `suggest_product_photoshoot_prompt` on the product image.
6.  Call `generate_product_photoshoot_image` using the resulting suggestion.
7.  Call `extract_brand_info_from_url` with a sample URL.

This provides a thorough test of the main generative workflows.

---

## Troubleshooting

### 403 PERMISSION_DENIED Error

If you encounter a `403 PERMISSION_DENIED` error when calling the `generate_image_imagen` tool, it means the service account your application is using does not have the necessary permissions to use the Vertex AI models.

To fix this, grant the "Vertex AI User" role to your service account by running the following `gcloud` command. Replace `YOUR_SERVICE_ACCOUNT_EMAIL` with the email of the service account you are using for authentication.

```bash
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID --member="serviceAccount:YOUR_SERVICE_ACCOUNT_EMAIL" --role="roles/aiplatform.user"
```

---

## Available Models

The following models are available for image generation:

- **`imagen4`**: The base Imagen 4 model, offering a balance of quality and performance.
- **`imagen4-ultra`**: The highest quality Imagen 4 model, ideal for detailed and photorealistic images.
- **`imagen-fast`**: A faster version of the Imagen 4 model, optimized for speed.

For more information on the Imagen models, please refer to the [official documentation](https://cloud.google.com/vertex-ai/generative-ai/docs/models/imagen/4-0-generate-preview-06-06) and the [API reference](https://cloud.google.com/vertex-ai/generative-ai/docs/model-reference/imagen-api#python_1).

---

## Testing the API with `curl`

### Successful Requests

#### Example 1: Generate a single image with the `imagen4` model (default settings)

```bash
curl -X POST http://127.0.0.1:5001/generate-image \
-H "Content-Type: application/json" \
-d '{
    "prompt": "A cinematic, wide-angle shot of a futuristic city at sunset",
    "model": "imagen4"
}'
```

#### Example 2: Generate two images with the `imagen-fast` model and a 16:9 aspect ratio

```bash
curl -X POST http://127.0.0.1:5001/generate-image \
-H "Content-Type: application/json" \
-d '{
    "prompt": "A photorealistic portrait of a golden retriever wearing a monocle",
    "model": "imagen-fast",
    "number_of_images": 2,
    "aspect_ratio": "16:9"
}'
```

#### Example 3: Generate an image with the `imagen4-ultra` model and a negative prompt

```bash
curl -X POST http://127.0.0.1:5001/generate-image \
-H "Content-Type: application/json" \
-d '{
    "prompt": "A logo for a new coffee shop called \"The Daily Grind\"",
    "model": "imagen4-ultra",
    "negative_prompt": "no text"
}'
```

### Error Responses

#### Example 1: Invalid aspect ratio

```bash
curl -X POST http://127.0.0.1:5001/generate-image \
-H "Content-Type: application/json" \
-d '{
    "prompt": "A test prompt",
    "model": "imagen4",
    "aspect_ratio": "2:1"
}'
```

Response:

```json
{
  "detail": "Invalid aspect ratio: 2:1. Supported ratios are: ['1:1', '3:4', '4:3', '9:16', '16:9']"
}
```

#### Example 2: Prompt too long

```bash
curl -X POST http://127.0.0.1:5001/generate-image \
-H "Content-Type: application/json" \
-d '{
    "prompt": "a very long prompt that exceeds the token limit...",
    "model": "imagen4"
}'
```

Response:

```json
{
  "detail": "Prompt is too long. Maximum token count is 480, but got 500."
}
```

### Refresh a Signed URL

This endpoint provides a new, temporary signed URL for an existing image.

- **URL**: `/images/{filename}`
- **Method**: `GET`
- **Success Response**:
  ```json
  {
    "signed_url": "https://storage.googleapis.com/..."
  }
  ```

---

## Choosing Between `image_url`, `gcs_uri`, and `signed_url`

The API returns three URLs to provide flexibility for different use cases.

### `signed_url` (https://storage.googleapis.com/...)

- **How it Works:** This is a temporary, secure link to the image directly in Google Cloud Storage. It grants time-limited access to the private object.
- **When to Use It:** This is the **recommended URL for most use cases**, especially for displaying images in a web frontend.
- **Pros:**
  - **High Performance & Low Latency:** The client fetches the image directly from GCS, which is fast and efficient.
  - **Secure:** The link expires automatically, preventing permanent public access.
- **Con:**
  - **Temporary:** The URL will stop working after a set time (currently 15 minutes).

### `image_url` (`/images/{filename}`)

- **How it Works:** This is an API endpoint that, when called, generates a _new_ `signed_url` and returns it in a JSON response. It acts as a manual refresh mechanism.
- **When to Use It:** Use this endpoint if a `signed_url` has expired and you need to generate a new one for a client.
- **Pros:**
  - **Simple Refresh:** Provides a consistent way to get a new, valid URL for an image.
- **Con:**
  - **Requires an API Call:** It's an extra step compared to using the `signed_url` directly.

### `gcs_uri` (`gs://...`)

- **How it Works:** This is the direct and permanent identifier for the object in Google Cloud Storage.
- **When to Use It:** This is ideal for **backend services, data pipelines, or other server-side processes** that have their own secure authentication to Google Cloud.
- **Pros:**
  - **Permanent Reference:** This URI is the canonical identifier for the object.
- **Con:**
  - **Not for Public Use:** This URI is not a web link and cannot be used directly in a browser `<img>` tag. It requires the client to be authenticated with Google Cloud and have the necessary permissions to access the bucket.

---

## Running Tests

### Unit Tests

To run the Python unit tests, use the following command from the `genmedia-api` directory:

```bash
PYTHONPATH=. pytest
```

### End-to-End Tests

This project uses Playwright for end-to-end testing against a live server instance. These tests validate the full request/response cycle for the API endpoints.

To run the Playwright tests, use the following command from the `genmedia-api` directory:

```bash
npm test
```

The tests are configured to run serially to avoid hitting API rate limits.
