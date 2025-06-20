import os
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioConnectionParams

def create_agent():
    # TODO Fix timeout issues
    # Blocked by https://github.com/google/adk-python/issues/1086

    # MCP Client (STDIO)
    # assumes you've installed the MCP server on your path
    veo = MCPToolset(
        connection_params=StdioConnectionParams(
            server_params={
                "command": "/Users/pauldatta/go/bin/mcp-veo-go",
                "env": dict(os.environ, PROJECT_ID=os.getenv("GCP_PROJECT_ID")),
            }
        ),
    )

    chirp3 = MCPToolset(
        connection_params=StdioConnectionParams(
            server_params={
                "command": "/Users/pauldatta/go/bin/mcp-chirp3-go",
                "env": dict(os.environ, PROJECT_ID=os.getenv("GCP_PROJECT_ID")),
            }
        ),
    )

    imagen = MCPToolset(
        connection_params=StdioConnectionParams(
            server_params={
                "command": "/Users/pauldatta/go/bin/mcp-imagen-go",
                "env": dict(os.environ, PROJECT_ID=os.getenv("GCP_PROJECT_ID")),
            }
        )
    )

    lyria = MCPToolset(
        connection_params=StdioConnectionParams(
            server_params={
                "command": "/Users/pauldatta/go/bin/mcp-lyria-go",
                "env": dict(os.environ, PROJECT_ID=os.getenv("GCP_PROJECT_ID")),
            }
        )
    )
    # MCP Client (SSE)
    # assumes you've started the MCP server separately
    # e.g. mcp-imagen-go --transport sse
    # from google.adk.tools.mcp_tool.mcp_toolset import SseServerParams
    # remote_imagen, _ = MCPToolset(
    #     connection_params=SseServerParams(url="http://localhost:8080/sse"),
    # )

    avtool = MCPToolset(
        connection_params=StdioConnectionParams(
            server_params={
                "command": "/Users/pauldatta/go/bin/mcp-avtool-go",
                "env": dict(os.environ, PROJECT_ID=os.getenv("GCP_PROJECT_ID")),
            }
        )
    )


    root_agent = LlmAgent(
        model="gemini-2.5-flash",
        name="genmedia_agent",
        instruction="""You're a creative assistant that can help users with creating audio, images, and video via your generative media tools. You also have the ability to composit these using your available tools.
            Feel free to be helpful in your suggestions, based on the information you know or can retrieve from your tools.
            If you're asked to translate into other languages, please do.
            """,
        tools=[
            imagen,
            chirp3,
            veo,
            avtool,
            lyria,
        ],
    )
    return root_agent

# This function will be called by the Flask app
# It needs to align with how the LlmAgent expects to be invoked.
# Typically, you might use agent.chat() or a similar method.
def invoke_agent(data: dict) -> dict:
    """
    Invokes the ADK agent with the given data.
    'data' should contain a 'query' field for the agent.
    """
    query = data.get("query")
    if not query:
        return {"error": "No query provided for the agent"}

    # Example of how to interact with the LlmAgent
    # The actual method might be .chat(), .invoke(), etc., depending on ADK version and usage.
    # For simplicity, let's assume a synchronous interaction.
    # You might need to adapt this based on the LlmAgent's interface.
    
    # ADK LlmAgent typically uses a chat-like interface.
    # We'll send the query as a user message.
    
    # The LlmAgent.chat() method usually takes a string prompt.
    # We need to ensure the response is serializable (e.g., dict or string).
    
    try:
        # For LlmAgent, the interaction is often via a chat history or direct prompt.
        # If root_agent.chat expects a string:
        agent = create_agent()
        response_content = agent.chat(prompt=query) # Or agent.invoke(input=query)
        
        # The response from agent.chat() is usually a string or a message object.
        # We need to return a dictionary.
        return {
            "status": "success",
            "agent_response": response_content 
        }
    except Exception as e:
        print(f"Error invoking ADK agent: {e}")
        return {
            "status": "error",
            "message": str(e)
        }