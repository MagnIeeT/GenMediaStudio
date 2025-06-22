import asyncio
from fastmcp import Client
import httpx

async def main():
    try:
        # Connect to the MCP server we just created
        async with Client("http://127.0.0.1:5001/mcp-server/mcp") as client:
            
            # List the tools that were automatically generated
            tools = await client.list_tools()
            print("Generated Tools:")
            for tool in tools:
                print(f"- {tool.name}")
                
            # Call one of the generated tools
            print("\n\nCalling tool 'generate_image'...")
            image = await client.call_tool("generate_image", {"prompt": "a cat"})
            print(f"Result:\n{image[0].text}")
    except httpx.ConnectError as e:
        print("Connection failed.")
        raise e

if __name__ == "__main__":
    asyncio.run(main())