"""
A client for testing the deployed Vertex AI Agent Engine.

This script connects to the agent using its resource name (AGENT_ID)
and sends a test query to it. It's a simple way to verify that the
deployed agent is functioning correctly and can be reached.

Usage:
    - Ensure your .env file has the correct AGENT_ID, GCP_PROJECT_ID,
      and GCP_LOCATION.
    - Run the script: python genmedia-api/test_agent_engine_client.py
"""
import os
import asyncio
import vertexai
from dotenv import load_dotenv
from vertexai import agent_engines
from google.adk.sessions import VertexAiSessionService

async def main():
    """Initializes Vertex AI, creates a session, connects to the agent, and runs a test query."""
    # Load environment variables from .env file
    load_dotenv()

    # Read required configuration from environment
    project_id = os.getenv("GCP_PROJECT_ID")
    location = os.getenv("GCP_LOCATION")
    agent_id = os.getenv("AGENT_ID")
    user_id = "test-user-123"  # A unique ID for the end-user

    print("Connecting to Vertex AI Agent Engine...")

    if not all([project_id, location, agent_id]):
        print("\n❌ Connection failed: Missing required environment variables.")
        print(
            "Please ensure GCP_PROJECT_ID, GCP_LOCATION, and AGENT_ID are set in your .env file."
        )
        return

    session = None
    try:
        # Initialize the Vertex AI SDK
        vertexai.init(project=project_id, location=location)

        # Initialize the session service
        session_service = VertexAiSessionService(project_id, location)

        # Create a new session for the conversation
        session = await session_service.create_session(
            app_name=agent_id, user_id=user_id
        )
        print(f"✅ Created session: {session.id}")

        # Get the deployed agent
        agent = agent_engines.get(agent_id)
        print(f"✅ Successfully connected to agent: {agent_id}")

        # Send a query to the agent
        print("\n--- Sending test prompt ---")
        prompt = "Hi"
        print(f'>> You: "{prompt}"')

        response_stream = agent.stream_query(message=prompt, session_id=session.id, user_id=user_id)

        print('<< Agent: ', end="", flush=True)
        for event in response_stream:
            # The response is streamed in chunks, so we process them as they arrive.
            if "content" in event and "parts" in event["content"]:
                for part in event["content"]["parts"]:
                    if "text" in part:
                        print(part["text"], end="", flush=True)
        
        print() # For a final newline
        print("\n--- Test complete ---")

    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        print(
            "\nPlease check that the AGENT_ID is correct and that you have authenticated."
        )
    finally:
        # Clean up the session
        if session:
            await session_service.delete_session(
                app_name=agent_id, user_id=user_id, session_id=session.id
            )
            print(f"✅ Deleted session: {session.id}")


if __name__ == "__main__":
    asyncio.run(main())
