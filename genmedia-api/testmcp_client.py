import asyncio
from fastmcp import Client
import httpx
import json


async def main():
    """
    Runs a series of tests against the GenMediaAPI MCP server, with optimizations
    to run independent tests in parallel.
    """
    try:
        # Connect to the MCP server
        # async with Client("http://127.0.0.1:5001/mcp-server/mcp") as client:
        # async with Client("https://genmedia-api-535227831889.asia-southeast1.run.app/mcp-server/mcp") as client:
        # async with Client("https://genmedia-mcp-server-ejm4mfynia-uc.a.run.app/mcp") as client:
        async with Client("https://genmedia-mcp-server-ejm4mfynia-uc.a.run.app/mcp/") as client:
        # async with Client("http://127.0.0.1:8080/mcp-server/mcp") as client:
            print("--- Connected to MCP Server ---")

            # List available tools
            tools = await client.list_tools()
            print("Available Tools:")
            tool_names = [tool.name for tool in tools]
            print(f"- {', '.join(tool_names)}")
            assert "generate_image" in tool_names

            # --- Parallel Image Generation (Tests 1 & 2) ---
            print("\n--- Tests 1 & 2: Calling 'generate_image' in parallel ---")
            person_image_params = {
                "prompt": "A photorealistic image of a person, 4k, high resolution",
                "add_watermark": False,
            }
            person_image_task = asyncio.create_task(
                client.call_tool("generate_image", person_image_params)
            )

            product_image_params = {
                "prompt": "A photorealistic image of a product, 4k, high resolution",
                "add_watermark": False,
            }
            product_image_task = asyncio.create_task(
                client.call_tool("generate_image", product_image_params)
            )
            person_image_result, product_image_result = await asyncio.gather(
                person_image_task, product_image_task
            )

            # Process person image result
            person_image_data = json.loads(person_image_result.content[0].text)
            if not isinstance(person_image_data, list):
                person_image_data = [person_image_data]
            print(f"Person Image Result: {json.dumps(person_image_data, indent=2)}")
            assert len(person_image_data) > 0
            assert "gcs_uri" in person_image_data[0]
            person_filename = person_image_data[0]["image_url"].split("/")[-1]

            # Process product image result
            product_image_data = json.loads(product_image_result.content[0].text)
            if not isinstance(product_image_data, list):
                product_image_data = [product_image_data]
            print(f"Product Image Result: {json.dumps(product_image_data, indent=2)}")
            assert len(product_image_data) > 0
            assert "gcs_uri" in product_image_data[0]
            product_gcs_uri = product_image_data[0]["gcs_uri"]

            # --- Independent Tests in Parallel (Tests 3, 4, 5, 7) ---
            print("\n--- Running independent tests in parallel ---")
            get_url_task = client.call_tool(
                "get_image_url", {"filename": person_filename}
            )
            vton_task = client.call_tool(
                "virtual_try_on",
                {
                    "person_image": "https://images.pexels.com/photos/2787341/pexels-photo-2787341.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=2",
                    "product_image": product_gcs_uri,
                    "person_image_mime_type": "image/jpeg",
                    "product_image_mime_type": "image/png",
                    "add_watermark": False,
                },
            )
            suggestion_task = client.call_tool(
                "suggest_product_photoshoot_prompt", {"image": product_gcs_uri}
            )
            brand_info_task = client.call_tool(
                "extract_brand_info_from_url", {"url": "https://www.google.com"}
            )

            results = await asyncio.gather(
                get_url_task,
                vton_task,
                suggestion_task,
                brand_info_task,
                return_exceptions=True,
            )

            # --- Process and Assert Results from Parallel Tests ---
            (
                get_url_result,
                vton_result,
                suggestion_result,
                brand_info_result,
            ) = results

            # Test 3 Result
            print("\n--- Test 3 Result (from parallel execution) ---")
            get_url_data = json.loads(get_url_result.content[0].text)
            print(f"Result: {json.dumps(get_url_data, indent=2)}")
            assert "signed_url" in get_url_data
            assert get_url_data["signed_url"].startswith(
                "https://storage.googleapis.com"
            )

            # Test 4 Result
            print("\n--- Test 4 Result (from parallel execution) ---")
            if isinstance(vton_result, Exception):
                print(f"VTON tool call failed: {vton_result}")
                raise vton_result
            vton_data = json.loads(vton_result.content[0].text)
            print(f"Result: {json.dumps(vton_data, indent=2)}")
            assert "generated_vton_images" in vton_data
            assert len(vton_data["generated_vton_images"]) > 0
            assert "gcs_uri" in vton_data["generated_vton_images"][0]

            # Test 5 Result
            print("\n--- Test 5 Result (from parallel execution) ---")
            suggestion_data = json.loads(suggestion_result.content[0].text)
            print(f"Result: {json.dumps(suggestion_data, indent=2)}")
            assert "suggested_prompt" in suggestion_data
            assert len(suggestion_data["suggested_prompt"]) > 10
            suggested_prompt = suggestion_data["suggested_prompt"]
            photoshoot_input_gcs_uri = suggestion_data["input_image_gcs_uri"]

            # Test 7 Result
            print("\n--- Test 7 Result (from parallel execution) ---")
            brand_info_data = json.loads(brand_info_result.content[0].text)
            print(f"Result: {json.dumps(brand_info_data, indent=2)}")
            assert "colors" in brand_info_data
            assert "primary_color" in brand_info_data["colors"]

            # --- Dependent Test (Test 6) ---
            print("\n--- Test 6: Calling 'generate_product_photoshoot_image' ---")
            photoshoot_result = await client.call_tool(
                "generate_product_photoshoot_image",
                {
                    "input_image_gcs_uri": photoshoot_input_gcs_uri,
                    "prompt": suggested_prompt,
                },
            )
            photoshoot_data = json.loads(photoshoot_result.content[0].text)
            print(f"Result: {json.dumps(photoshoot_data, indent=2)}")
            assert "generated_images" in photoshoot_data
            assert len(photoshoot_data["generated_images"]) > 0
            assert "gcs_uri" in photoshoot_data["generated_images"][0]

            print("\n--- All tests completed successfully! ---")

    except httpx.ConnectError as e:
        print("\n--- Connection Failed ---")
        print("Could not connect to the MCP server at http://127.0.0.1:5001.")
        print("Please ensure the server is running.")
        raise e
    except Exception as e:
        print("\n--- An unexpected error occurred ---")
        print(f"Error: {e}")
        raise e


if __name__ == "__main__":
    asyncio.run(main())
