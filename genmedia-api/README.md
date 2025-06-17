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

## Testing the API

You can test the API using `curl` or a dedicated API client like Postman.

### 1. Using `curl`

`curl` is a command-line tool for transferring data with URLs.

#### Example: Generate an image with the `flash` model

```bash
curl -X POST http://127.0.0.1:5001/generate-image \
-H "Content-Type: application/json" \
-d '{
    "prompt": "A cinematic, wide-angle shot of a futuristic city at sunset",
    "model": "flash"
}'
```

A successful request will return a JSON object with a URL that points back to this API.

```json
{
  "image_url": "/images/some-unique-id.png"
}
```

Your front-end application should then use this URL to display the image. For example:

```html
<img src="http://127.0.0.1:5001/images/some-unique-id.png" />
```

The API will securely fetch the image from the private storage bucket and serve it to the browser.

### 2. Using an API Client (Postman, Insomnia, etc.)

API clients provide a user-friendly interface for making API requests.

1.  **Create a new request:**
    -   Set the method to `POST`.
    -   Set the URL to `http://127.0.0.1:5001/generate-image`.
2.  **Set the headers:**
    -   Add a header with the key `Content-Type` and the value `application/json`.
3.  **Set the body:**
    -   Select the "Body" tab.
    -   Choose the "raw" option and select "JSON" from the dropdown.
    -   Paste your JSON payload into the text area:
      ```json
      {
        "prompt": "A beautiful watercolor painting of a cherry blossom tree",
        "model": "flash"
      }
      ```
4.  **Send the request.** The response, containing the `image_url`, will appear in the response panel. You can then use this URL to view the image.

---
## Next Level: Interactive Documentation (Swagger/OpenAPI)

For a more professional developer experience, we can add interactive documentation using Swagger (OpenAPI). This would create a webpage where developers can read about your API and try it out live.

This typically involves:
1.  Adding a library like `flasgger` to the project.
2.  Adding special comments (docstrings) to your Flask routes.
3.  The library then automatically generates the interactive documentation page.

If you'd like to add this, just let me know!