"""
This module defines the GenMedia agent for deployment.

The `root_agent` is the core definition used for two purposes:
1.  Local development and testing using the `adk web` command.
2.  Deployment to the Vertex AI Agent Engine via the `deploy_agent.py` script.
"""

import sys
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool.mcp_toolset import (
    MCPToolset,
    StreamableHTTPConnectionParams,
)
from . import config

# 1. Define the toolset by connecting to the MCP server
# The URL is made configurable to support different environments (local vs. deployed)
print(f"Connecting to MCP Server at: {config.MCP_SERVER_URL}")
mcp_tools = MCPToolset(
    connection_params=StreamableHTTPConnectionParams(url=config.MCP_SERVER_URL),
    errlog=sys.stderr,
)

# 2. Define the root agent. This object is used for deployment and local testing.
root_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="genmedia_agent",
    instruction="""You're a creative assistant that can help users with creating audio, images, and video via your generative media tools. You also have the ability to composit these using your available tools.
        Feel free to be helpful in your suggestions, based on the information you know or can retrieve from your tools.
        If you're asked to translate into other languages, please do.
        """,
    tools=[mcp_tools],
)
