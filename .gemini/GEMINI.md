# GenMediaStudio Project Guide

## 1. Project Overview

GenMediaStudio is a full-stack application designed to be a comprehensive suite for generative media creation. It consists of a Next.js web frontend and a Python FastAPI backend that leverages Google Cloud's Vertex AI for generative capabilities.

The overall architecture is a monorepo containing the `web-frontend` and the `genmedia-api`.

## 2. Tech Stack

### Backend (`genmedia-api`)
- **Framework**: FastAPI
- **Language**: Python
- **Key Libraries**:
    - `google-cloud-aiplatform`: For interacting with Vertex AI models.
    - `pydantic`: For data validation.
    - `uvicorn`: As the ASGI server.
- **Testing**:
    - **Unit Tests**: `pytest`
    - **E2E Tests**: `Playwright`
- **CI/CD &- Infrastructure**:
    - **CI/CD**: GitHub Actions
    - **Deployment**: Docker container on Google Cloud Run
    - **Infrastructure as Code**: Terraform for managing GCP resources (Service Accounts, Workload Identity Federation, etc.).

### Frontend (`web-frontend`)
- **Framework**: Next.js (with App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS with shadcn/ui components.
- **Authentication**: NextAuth.js with a Google Provider, using Firebase for user data persistence.
- **API Communication**: tRPC for typesafe client-server communication.
- **Testing**: Playwright for E2E tests.

## 3. Development Workflow

### General
- **Version Control**: Git, with a strong preference for Conventional Commits (e.g., `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`). Please adhere to this format for commit messages.
- **Dependencies**:
    - Python dependencies are managed with `pip` and a `requirements.txt` file inside `genmedia-api`. Always work within the activated virtual environment (`source venv/bin/activate`).
    - Frontend dependencies are managed with `npm`.

### Running the Project

**Backend API (`genmedia-api`)**
1.  Navigate to the `genmedia-api` directory.
2.  Ensure your Python virtual environment is activated.
3.  Install dependencies: `pip install -r requirements.txt` and `npm install` (for Playwright).
4.  Run the server: `python run.py`

**Frontend (`web-frontend`)**
1.  Navigate to the `web-frontend` directory.
2.  Install dependencies: `npm install`.
3.  Run the development server: `npm run dev`.

### Running Tests

- **Backend Unit Tests**: From the `genmedia-api` directory, run `pytest`.
- **Backend E2E Tests**: From the `genmedia-api` directory, run `npx playwright test`.
- **Frontend E2E Tests**: From the `web-frontend` directory, run `npx playwright test`.

## 4. Coding Conventions

- **General**: Maintain the existing code style. Use linters and formatters where configured.
- **Python**: Follow PEP 8 guidelines. Use type hints for all function signatures and variables where appropriate. The codebase is modular, so new functionality should be placed in the appropriate module (e.g., `app/image_generation.py`).
- **TypeScript/React**: Follow standard conventions for Next.js and React. Use functional components with hooks. Keep components small and focused on a single responsibility.

## 5. Core Principle: Non-Destructive Changes

When making changes, you must prioritize **incremental and non-destructive updates**.

-   **DO NOT** remove or replace existing code unless there is a clear and explicit reason to do so (e.g., refactoring, removing deprecated features).
-   When adding new items to a list, configuration, or file, **append** the new items without altering the existing ones.
-   Always verify that your changes do not unintentionally remove or modify unrelated parts of the code.

This principle is critical to avoid regressions and unnecessary rework.

## 6. Generative Models

The application is built to support a variety of generative models via Vertex AI.. When adding new features, consider this multi-modal goal.

-   **Image Generation**: Imagen 4 models
-   **Video Generation**: Veo models.
-   **Music Generation**: Lyria models.
-   **Speech Generation**: Chirp models.

## 7. Terraform

When editing Terraform files (`.tf`), be extremely careful with string formatting, especially when using variable interpolation. The project has a history of syntax errors in `main.tf` due to malformed strings.

### Key Guidelines:
- **Validate Before Committing**: Before you commit any changes to `.tf` files, always run `terraform validate` from within the `genmedia-api/terraform` directory to catch syntax errors early.
- **String Interpolation**: When embedding variables in a string, use the standard `${var.name}` syntax.
- **Escaping Quotes**: If you need to include literal quotes inside a string, you must escape them with a backslash (`\`).

**Example from the codebase:**

A common point of failure has been the `attribute_condition` in the `google_iam_workload_identity_pool_provider` resource.

*   **Incorrect (malformed):**
    ```hcl
    # This will cause a parsing error because the inner quotes are not escaped.
    attribute_condition = "attribute.repository == "${var.github_repository}""
    ```

*   **Correct:**
    ```hcl
    # The inner quotes are correctly escaped with backslashes.
    attribute_condition = "attribute.repository == \"${var.github_repository}\""
    ```