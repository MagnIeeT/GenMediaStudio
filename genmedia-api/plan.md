### Project Summary

This work introduces a new **AI Agent** and a **Virtual Try-On (VTON)** feature, significantly expanding the project's capabilities. It also includes a new **Brand Kit** management feature and refactors the existing image generation logic.

### Key Changes

1.  **AI Agent Integration (`agent/`)**
    *   A new `agent` has been created using the `google-adk` library.
    *   It connects to a **Media Composition Platform (MCP)** server to expose the API's capabilities as tools.
    *   The agent is configured to use the `gemini-2.5-flash` model.

2.  **Virtual Try-On (VTON) Feature (`app/image_generation.py`, `app/routes.py`)**
    *   A new `/virtual-try-on` endpoint has been added to the API.
    *   This feature takes a person's image and a product image and generates a new image with the person "wearing" a product.
    *   It supports both GCS URIs and base64-encoded images as input.
    *   The generated images are uploaded to GCS, and a signed URL is returned.

3.  **Brand Kit Management (`app/brand_kit.py`, `app/routes.py`)**
    *   A new set of CRUD endpoints (`/brand-kits`) has been added to manage brand kits.
    *   Brand kits store information like colors, logos, and fonts.
    *   The data is stored in Firestore.

4.  **Image Generation Refactor (`app/image_generation.py`, `app/routes.py`)**
    *   The image generation logic has been updated to use the `imagen-4` models.
    *   Input validation has been improved with Pydantic models and enums for API parameters.
    *   Error handling has been made more robust.

5.  **API and Tooling (`run.py`)**
    *   The main application now includes a `FastMCP` server to expose functions as tools for the AI agent.
    *   New tools have been created for `virtual_try_on`, `generate_image`, and `get_image_url`.

6.  **Dependencies and Configuration**
    *   New dependencies have been added to `requirements.txt`, including `google-adk`, `fastmcp`, and `google-cloud-firestore`.
    *   The `pyproject.toml` file has been removed, and a `.pre-commit-config.yaml` file has been added, suggesting a change in the project's linting and formatting setup.
