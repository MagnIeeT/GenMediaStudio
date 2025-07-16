import asyncio
from fastmcp import Client
import httpx
import json


async def main():
    """
    Runs a series of tests against the GenMediaAPI MCP server.
    """
    try:
        # Connect to the MCP server
        async with Client("http://127.0.0.1:5001/mcp-server/mcp") as client:
            print("--- Connected to MCP Server ---")

            # List available tools
            tools = await client.list_tools()
            print("Available Tools:")
            for tool in tools:
                print(f"- {tool.name}")

            # --- Test 1: Generate a 'person' image ---
            print("\n--- Test 1: Calling 'generate_image' (Person) ---")
            person_image_str = await client.call_tool(
                "generate_image",
                {"prompt": "full body photo of a woman standing, neutral background"},
            )
            person_image_result_list = json.loads(person_image_str[0].text)
            # Ensure we have a list to handle single or multiple image results
            if not isinstance(person_image_result_list, list):
                person_image_result_list = [person_image_result_list]
            print(f"Result: {json.dumps(person_image_result_list, indent=2)}")

            # Extract details for subsequent tests
            person_gcs_uri = person_image_result_list[0]["gcs_uri"]
            person_filename = person_image_result_list[0]["image_url"].split("/")[-1]

            # --- Test 2: Generate a 'product' image ---
            print("\n--- Test 2: Calling 'generate_image' (Product) ---")
            product_image_str = await client.call_tool(
                "generate_image",
                {"prompt": "a stylish red dress on a plain white background"},
            )
            product_image_result_list = json.loads(product_image_str[0].text)
            if not isinstance(product_image_result_list, list):
                product_image_result_list = [product_image_result_list]
            print(f"Result: {json.dumps(product_image_result_list, indent=2)}")
            product_gcs_uri = product_image_result_list[0]["gcs_uri"]

            # --- Test 3: Get a fresh signed URL for the person image ---
            print(f"\n--- Test 3: Calling 'get_image_url' for {person_filename} ---")
            get_url_str = await client.call_tool(
                "get_image_url", {"filename": person_filename}
            )
            get_url_result = json.loads(get_url_str[0].text)
            print(f"Result: {json.dumps(get_url_result, indent=2)}")
            assert "signed_url" in get_url_result

            # --- Test 4: Perform Virtual Try-On ---
            print("\n--- Test 4: Calling 'virtual_try_on' ---")
            vton_str = await client.call_tool(
                "virtual_try_on",
                {"person_image": person_gcs_uri, "product_image": product_gcs_uri},
            )
            vton_result = json.loads(vton_str[0].text)
            print(f"Result: {json.dumps(vton_result, indent=2)}")

            # --- Test 5: Suggest a photoshoot prompt for the product ---
            print("\n--- Test 5: Calling 'suggest_product_photoshoot_prompt' ---")
            suggestion_str = await client.call_tool(
                "suggest_product_photoshoot_prompt", {"image": product_gcs_uri}
            )
            suggestion_result = json.loads(suggestion_str[0].text)
            print(f"Result: {json.dumps(suggestion_result, indent=2)}")
            suggested_prompt = suggestion_result["suggested_prompt"]
            photoshoot_input_gcs_uri = suggestion_result["input_image_gcs_uri"]

            # --- Test 6: Generate a new photoshoot image ---
            print("\n--- Test 6: Calling 'generate_product_photoshoot_image' ---")
            photoshoot_str = await client.call_tool(
                "generate_product_photoshoot_image",
                {
                    "input_image_gcs_uri": photoshoot_input_gcs_uri,
                    "prompt": suggested_prompt,
                },
            )
            photoshoot_result = json.loads(photoshoot_str[0].text)
            print(f"Result: {json.dumps(photoshoot_result, indent=2)}")

            # --- Test 7: Extract Brand Info from a URL ---
            print("\n--- Test 7: Calling 'extract_brand_info_from_url' ---")
            brand_info_str = await client.call_tool(
                "extract_brand_info_from_url", {"url": "https://www.google.com"}
            )
            brand_info_result = json.loads(brand_info_str[0].text)
            print(f"Result: {json.dumps(brand_info_result, indent=2)}")
            assert "colors" in brand_info_result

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
