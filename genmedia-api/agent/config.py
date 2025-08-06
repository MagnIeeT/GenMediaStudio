"""Agent Configuration"""

import os
from dotenv import load_dotenv

# Load environment variables from a .env file if it exists
load_dotenv()

# The ID of the agent after it has been deployed to Vertex AI Agent Engine.
# This is required by the client to interact with the deployed agent.
AGENT_ID = os.getenv("AGENT_ID")

# The URL of the Media Composition Platform (MCP) server.
# This is used by the agent to connect to its tools.
# It defaults to the production server for deployment purposes.
# For local development, override this in a .env file.
# MCP_SERVER_URL = os.getenv(
#     "MCP_SERVER_URL",
#     "https://genmedia-api-535227831889.asia-southeast1.run.app/mcp-server/mcp",
# )

MCP_SERVER_URL = os.getenv(
    "MCP_SERVER_URL",
    "https://genmedia-mcp-server-ejm4mfynia-uc.a.run.app/mcp/",
)



# Google Cloud Project, Location, and Staging Bucket for Vertex AI
GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID", "alchemy-463304")
GCP_LOCATION = os.getenv("GCP_LOCATION", "us-central1")
GCS_STAGING_BUCKET = os.getenv("GCS_STAGING_BUCKET")

# ADK Deployment Configuration
GOOGLE_GENAI_USE_VERTEXAI = os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "True")
AGENT_PATH = os.getenv("AGENT_PATH", ".")
SERVICE_NAME = os.getenv("SERVICE_NAME", "genmedia-agent-service")
APP_NAME = os.getenv("APP_NAME", "genmedia-agent-app")
