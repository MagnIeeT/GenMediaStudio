"""
Deploys the GenMedia agent to the Vertex AI Agent Engine.

This script packages and deploys the agent defined in `agent.py`.
It follows the official deployment process using the Vertex AI SDK.

After a successful deployment, it will print the resource name of the
deployed agent. This value must be set as the `AGENT_ID` environment
variable for the FastAPI application to connect to the agent.

Usage:
    python -m agent.deploy_agent
"""

import os
import vertexai
from dotenv import load_dotenv
from vertexai import agent_engines
from .agent import root_agent


def main():
    """Initializes Vertex AI, deploys the agent, and prints the resource name."""
    # Load environment variables from .env file
    load_dotenv()

    # Read required configuration from environment
    project_id = os.getenv("GCP_PROJECT_ID")
    location = os.getenv("GCP_LOCATION")
    staging_bucket = os.getenv("GCS_STAGING_BUCKET")

    print("Deploying agent to Vertex AI Agent Engine...")

    if not all([project_id, location, staging_bucket]):
        print("\n❌ Deployment failed: Missing required environment variables.")
        print(
            "Please ensure GCP_PROJECT_ID, GCP_LOCATION, and GCS_STAGING_BUCKET are set."
        )
        return

    try:
        # Initialize the Vertex AI SDK
        vertexai.init(
            project=project_id,
            location=location,
            staging_bucket=staging_bucket,
        )

        # Define the Python package requirements for the deployed agent
        requirements = [
            "google-cloud-aiplatform[adk,agent_engines]",
            "fastmcp",
        ]

        # Deploy the agent using the official agent_engines.create method
        remote_agent = agent_engines.create(
            agent_engine=root_agent,
            requirements=requirements,
            display_name="GenMedia Agent",
        )

        print("\n✅ Agent deployed successfully!")
        print(f"\nYour new agent ID (resource name) is: {remote_agent.name}")
        print(f"Agent Service Account: {remote_agent.user_info.service_account}")
        print("\nPlease set the AGENT_ID environment variable.")
        print(
            "Please also use the service account above to grant the 'Cloud Run Invoker' role."
        )

    except Exception as e:
        print(f"\n❌ Agent deployment failed: {e}")
        print(
            "\nPlease check your authentication, permissions, and that the GCS bucket exists."
        )


if __name__ == "__main__":
    main()
