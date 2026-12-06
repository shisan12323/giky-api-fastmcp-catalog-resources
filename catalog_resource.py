from pathlib import Path
import json
import os
import re

from fastmcp import FastMCP
from fastmcp.exceptions import ResourceError


KEY = re.compile(r"[a-z0-9][a-z0-9-]{0,95}")
MAX_BYTES = 2 * 1024 * 1024


def load_snapshot(path: Path):
    if not path.is_file():
        raise ValueError("Select a regular saved catalog file")
    with path.open("rb") as stream:
        contents = stream.read(MAX_BYTES + 1)
    if len(contents) > MAX_BYTES:
        raise ValueError("Saved catalog exceeds 2 MiB")
    payload = json.loads(contents)
    if not isinstance(payload, dict) or payload.get("currency") != "USD" or not isinstance(payload.get("models"), list):
        raise ValueError("Expected a saved Giky API USD catalog")
    return payload


def make_resources(snapshot):
    models = {}
    for row in snapshot["models"]:
        slug = row.get("slug")
        if not isinstance(slug, str) or not KEY.fullmatch(slug) or slug in models:
            raise ValueError("Invalid or duplicate model slug")
        if not isinstance(row.get("parameters"), dict):
            raise ValueError("Model parameters must be an operation map")
        models[slug] = row
    server = FastMCP("Giky local operation resource")

    @server.resource("giky://catalog/overview", mime_type="application/json")
    def overview() -> dict:
        return {
            "source": "saved_giky_catalog",
            "currency": snapshot["currency"],
            "models": [
                {"slug": slug, "operations": sorted(
                    key for key, value in models[slug]["parameters"].items() if KEY.fullmatch(key) and isinstance(value, dict)
                )}
                for slug in sorted(models)
            ],
        }

    @server.resource("giky://catalog/models/{model}/operations/{operation}", mime_type="application/json")
    def operation_schema(model: str, operation: str) -> dict:
        if not KEY.fullmatch(model) or not KEY.fullmatch(operation):
            raise ResourceError("Invalid catalog resource identifier")
        row = models.get(model, {})
        schema = row.get("parameters", {}).get(operation)
        if not isinstance(schema, dict):
            raise ResourceError("No saved operation schema matches this model and operation")
        return {
            "source": "saved_giky_catalog",
            "model": model,
            "operation": operation,
            "generation_available_in_snapshot": row.get("generationAvailable") is True,
            "input_schema": schema,
        }

    return server


if __name__ == "__main__":
    configured = os.environ.get("GIKY_SAVED_CATALOG")
    if not configured:
        raise SystemExit("Set GIKY_SAVED_CATALOG to a saved catalog JSON file")
    make_resources(load_snapshot(Path(configured))).run()
