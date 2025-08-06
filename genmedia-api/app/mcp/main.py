from fastapi import FastAPI
from fastmcp import FastMCP
import asyncio
import logging
import os
from .tools import (
    create_brand_kit_tool,
    suggest_ad_prompt_tool,
    generate_ad_tool,
    extract_brand_info_tool,
    generate_image_tool,
    get_image_tool,
    generate_audio_tool,
    get_audio_tool,
    virtual_try_on_tool,
    suggest_product_photoshoot_prompt_tool,
    generate_product_photoshoot_image_tool,
    product_recontextualisation_tool,
)

logger = logging.getLogger(__name__)
logging.basicConfig(format="[%(levelname)s]: %(message)s", level=logging.INFO)

mcp: FastMCP = FastMCP(name="GenMediaAPI")

# Register all MCP tools
mcp.tool(create_brand_kit_tool, name="create_brand_kit")
mcp.tool(suggest_ad_prompt_tool, name="suggest_ad_prompt")
mcp.tool(generate_ad_tool, name="generate_ad")
mcp.tool(extract_brand_info_tool, name="extract_brand_info_from_url")
mcp.tool(generate_image_tool, name="generate_image")
mcp.tool(get_image_tool, name="get_image_url")
mcp.tool(generate_audio_tool, name="generate_audio")
mcp.tool(get_audio_tool, name="get_audio_url")
mcp.tool(virtual_try_on_tool, name="virtual_try_on")
mcp.tool(
    suggest_product_photoshoot_prompt_tool,
    name="suggest_product_photoshoot_prompt",
)
mcp.tool(
    generate_product_photoshoot_image_tool,
    name="generate_product_photoshoot_image",
)
mcp.tool(product_recontextualisation_tool, name="product_recontextualisation")

# Main entry point for standalone MCP server
if __name__ == "__main__":
    logger.info(f"🚀 GenMedia MCP server started on port {os.getenv('PORT', 8080)}")
    asyncio.run(
        mcp.run_async(
            transport="streamable-http",
            host="0.0.0.0",
            port=int(os.getenv("PORT", 8080)),
        )
    )

# Legacy FastAPI mounting approach (kept for backward compatibility)
def create_fastapi_app():
    """Creates a FastAPI app with mounted MCP server for legacy usage"""
    app = FastAPI(title="GenMedia MCP Server", version="1.0.0")

    # Add health check endpoint
    @app.get("/health")
    def health_check():
        return {"status": "healthy", "service": "mcp-server"}

    @app.get("/")
    def read_root():
        return {
            "message": "GenMedia MCP Server",
            "endpoints": {
                "/health": "Health check",
                "/mcp": "MCP endpoint"
            }
        }

    # Mount MCP app
    mcp_app = mcp.http_app(path="/mcp", stateless_http=True)
    app.mount("/mcp", mcp_app)
    
    return app

# Create app instance for uvicorn
app = create_fastapi_app()

def mount_mcp_app(app: FastAPI):
    """
    Registers all MCP tools and mounts the MCP app to the main FastAPI app.
    This function is kept for backwards compatibility when called from run.py
    """
    mcp_app = mcp.http_app(path="/mcp", stateless_http=True)
    app.mount("/mcp-server", mcp_app)
    app.router.lifespan_context = mcp_app.lifespan
