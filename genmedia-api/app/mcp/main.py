from fastapi import FastAPI
from fastmcp import FastMCP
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

mcp: FastMCP = FastMCP(name="GenMediaAPI")


def mount_mcp_app(app: FastAPI):
    """
    Registers all MCP tools and mounts the MCP app to the main FastAPI app.
    """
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

    mcp_app = mcp.http_app(path="/", stateless_http=True)
    app.mount("/mcp-server/mcp", mcp_app)
    app.router.lifespan_context = mcp_app.lifespan
