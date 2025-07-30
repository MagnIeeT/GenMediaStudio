# GenMediaStudio

GenMedia Studio is a full-stack generative media creation suite. This monorepo contains the frontend app (Next.js) and the backend API (FastAPI). It's part of Project Alchemy.

[![GenMedia API CI](https://github.com/pauldatta/GenMediaStudio/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/pauldatta/GenMediaStudio/actions/workflows/ci.yml)
[![GenStudio App CI](https://github.com/pauldatta/GenMediaStudio/actions/workflows/ci-frontend.yml/badge.svg)](https://github.com/pauldatta/GenMediaStudio/actions/workflows/ci-frontend.yml)

## Local Development

**Prerequisites:** Node.js (v22+), Python (v3.11+), Git.

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/pauldatta/GenMediaStudio.git
    cd GenMediaStudio
    ```

2.  **Run the Backend (`genmedia-api`):**

    ```bash
    cd genmedia-api
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    npm install # For E2E tests
    cp .env.example .env
    # Edit .env with your Google Cloud details
    python run.py # Starts on http://127.0.0.1:5001
    ```

3.  **Run the Frontend (`web-frontend`):**
    In a new terminal, from the project root:
    ```bash
    cd web-frontend
    npm install
    cp .env.example .env.local
    # Edit .env.local with your Firebase and Google Cloud details
    npm run dev # Starts on http://localhost:3000
    ```

## CI/CD

This project uses GitHub Actions for automated CI/CD. Workflows are defined in the `.github/workflows` directory.

- **Backend API (`ci.yml`):**

  1.  Run Python unit tests.
  2.  Run Playwright E2E tests against the API.
  3.  Build a Docker image and push it to Google Artifact Registry.
  4.  Deploy the `genmedia-api` service to Google Cloud Run.

- **Frontend App (`ci-frontend.yml`):**

  1.  Run Vitest unit tests and Playwright E2E tests.
  2.  Build a Docker image and push it to Artifact Registry.
  3.  Deploy the `genstudio` service to Google Cloud Run.
