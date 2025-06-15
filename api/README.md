# GenMediaStudio API

This is the FastAPI backend for the GenMediaStudio application.

## Getting Started

### Prerequisites

- Python 3.8+
- pip

### Installation

1.  Clone the repository:
    ```bash
    git clone <repository-url>
    ```
2.  Navigate to the `api` directory:
    ```bash
    cd GenMediaStudio/api
    ```
3.  Create and activate a virtual environment:
    ```bash
    python -m venv venv
    source venv/bin/activate
    ```
4.  Install the dependencies:
    ```bash
    pip install -r requirements.txt
    ```

### Running the Application

To run the development server, use the following command from the `api` directory:

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.

## API Endpoints

The API provides the following endpoints:

-   `/brand-kit/color-palette`: Get the color palette for the brand.
-   `/brand-kit/logo-set`: Get the logo set for the brand.
-   `/brand-kit/fonts-styling`: Get the fonts and styling for the brand.
-   `/templates/create`: Create a new template.
-   `/templates/library`: Get the template library.
-   `/image-generation/product-shots`: Generate product shots.
-   `/settings/general`: Get the general settings.
