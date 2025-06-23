import os
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StreamableHTTPConnectionParams
from google.adk import Runner

# Define the MCP toolset to connect to the local FastMCP server
mcp_tools = MCPToolset(
    connection_params=StreamableHTTPConnectionParams(
        url="http://localhost:5001/mcp-server/mcp"
    )
)

# Configure the Gemini model with the project and location
project_id = os.getenv("GCP_PROJECT_ID")
location = os.getenv("GCP_LOCATION")

# Define the root agent for discovery by 'adk web'
root_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="genmedia_agent",
    instruction="""You're a creative assistant that can help users with creating audio, images, and video via your generative media tools. You also have the ability to composit these using your available tools.
        Feel free to be helpful in your suggestions, based on the information you know or can retrieve from your tools.
        If you're asked to translate into other languages, please do.
        """,
    tools=[mcp_tools]
)

# This function is called by the FastAPI '/interact' endpoint
def invoke_agent(data: dict) -> dict:
    """
    Invokes the ADK agent with the given data using the standard ADK runner.
    'data' should contain a 'query' field for the agent.
    """
    query = data.get("query")
    if not query:
        return {"error": "No query provided for the agent"}

    try:
        # Use the ADK's built-in runner to correctly execute the agent
        runner = Runner(root_agent)
        final_event = runner.run(query)
        
        # Extract the agent's final output from the event
        agent_output = final_event.get("agent_output", {}).get("output", "")

        return {
            "status": "success",
            "agent_response": agent_output
        }
    except Exception as e:
        print(f"Error invoking ADK agent: {e}")
        return {
            "status": "error",
            "message": str(e)
        }
