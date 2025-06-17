# GenMedia API

This document provides instructions on how to interact with the GenMedia API endpoints.

## Prerequisites

Make sure the Flask API server is running. You can start it with the following command from the `genmedia-api` directory:

```bash
python run.py
```

The API will be available at `http://127.0.0.1:5001`.

---

## Endpoints

### Generate an Image

This endpoint generates an image based on a text prompt using either the `flash` or `imagen` model.

- **URL**: `/generate-image`
- **Method**: `POST`
- **Headers**: `Content-Type: application/json`
- **Body**:
  ```json
  {
    "prompt": "Your text prompt for the image",
    "model": "flash"
  }
  ```
  - `prompt` (string, required): The description of the image you want to generate.
  - `model` (string, required): The model to use. Can be either `flash` or `imagen`.

---

## Testing the API with `curl`

#### Example: Generate an image with the `flash` model

```bash
curl -X POST http://127.0.0.1:5001/generate-image \
-H "Content-Type: application/json" \
-d '{
    "prompt": "A cinematic, wide-angle shot of a futuristic city at sunset",
    "model": "flash"
}'
```

A successful request will return a JSON object with two fields:
- `image_url`: A URL that points back to this API for serving the image directly to a browser.
- `gcs_uri`: The permanent Google Cloud Storage URI for the image, useful for backend services.

```json
{
  "image_url": "/images/some-unique-id.png",
  "gcs_uri": "gs://your-bucket-name/generated-images/some-unique-id.png"
}
```

Your front-end application should use the `image_url` to display the image, for example:

```html
<img src="http://127.0.0.1:5001/images/some-unique-id.png" />
```

---
## Choosing Between `image_url` and `gcs_uri`

The API returns two URLs to provide flexibility for different use cases.

### `image_url` (`/images/...`)

-   **How it Works:** This is a **proxied URL**. When your application requests this URL, it hits this API, which then securely fetches the image from the private Google Cloud Storage bucket and streams it back to the client.
-   **When to Use It:** Testing or with prototypes - might be slow though (obviously)
-   **Pros:**
    -   **Simple and Secure:** Your GCS bucket remains completely private. The client doesn't need any special permissions or credentials.
    -   **Hides Implementation Details:** You can change your storage backend later without affecting your clients.
-   **Con:**
    -   **Higher Latency:** Because this API acts as a middleman, there is a slight performance overhead. The image is downloaded to the API server and then uploaded to the client, which can be slower for very large files or high-traffic scenarios.

### `gcs_uri` (`gs://...`)

-   **How it Works:** This is the direct and permanent identifier for the object in Google Cloud Storage.
-   **When to Use It:** This is ideal for **backend services, data pipelines, or other server-side processes** that have their own secure authentication to Google Cloud.
-   **Pros:**
    -   **High Performance:** Your backend services can access the file directly from Google's infrastructure with very low latency.
    -   **Permanent Reference:** This URI is the canonical identifier for the object.
-   **Con:**
    -   **Not for Public Use:** This URI is not a web link and cannot be used directly in a browser `<img>` tag. It requires the client to be authenticated with Google Cloud and have the necessary permissions to access the bucket.

---
## Running Tests

To run the automated tests, use the following command from the `genmedia-api` directory:

```bash
PYTHONPATH=. pytest
```
