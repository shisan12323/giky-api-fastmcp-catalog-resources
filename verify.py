import asyncio
import json
from pathlib import Path

from fastmcp import Client

from catalog_resource import load_snapshot, make_resources


async def verify():
    snapshot = load_snapshot(Path("fixture-catalog.json"))
    server = make_resources(snapshot)
    async with Client(server) as client:
        assert await client.list_tools() == []
        assert [str(item.uri) for item in await client.list_resources()] == ["giky://catalog/overview"]
        templates = await client.list_resource_templates()
        assert [item.uriTemplate for item in templates] == ["giky://catalog/models/{model}/operations/{operation}"]
        source = (await client.read_resource("giky://catalog/overview"))[0]
        assert source.mimeType == "application/json"
        assert json.loads(source.text)["models"] == [{"slug": "fixture-still", "operations": ["image-to-image"]}]
        data = (await client.read_resource("giky://catalog/models/fixture-still/operations/image-to-image"))[0]
        result = json.loads(data.text)
        assert result["source"] == "saved_giky_catalog"
        assert result["generation_available_in_snapshot"] is False
        assert result["input_schema"] == snapshot["models"][0]["parameters"]["image-to-image"]
        assert "synthetic-other-field" not in data.text
        try:
            await client.read_resource("giky://catalog/models/fixture-still/operations/video-to-video")
        except Exception as error:
            assert "No saved operation schema matches" in str(error)
        else:
            raise AssertionError("Unknown operation unexpectedly returned a resource")
    print("FastMCP 4.2.7 exposed the saved catalog overview and one dynamic operation schema with zero tools.")


asyncio.run(verify())
