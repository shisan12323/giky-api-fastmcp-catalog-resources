# Saved Giky operation schemas as FastMCP resources

This local FastMCP server exposes a saved [Giky API](https://gikyapi.com/) media catalog to a client that needs to read exact operation schemas as reference material. It offers a catalog overview and a URI template. The overview enumerates saved model slugs and operations. The template returns the exact saved schema and the availability flag recorded in the snapshot. There are no invokable tools.

Create a Python 3.11 or later virtual environment and install the pinned dependency. To verify with synthetic data, run:

    python -m pip install -r requirements.txt
    python verify.py

For a stdio host, set GIKY_SAVED_CATALOG to one local saved catalog file and run catalog_resource.py with that environment and virtual environment interpreter. The sample URI giky://catalog/models/fixture-still/operations/image-to-image returns the saved schema. An unknown operation returns a resource error. The fixture uses the native FastMCP Client and runs with networking disabled.

The snapshot reader uses only the explicitly supplied local file and a 2 MiB size limit. It needs no credentials and never contacts Giky or creates media. Refresh actual schemas through the [Giky API docs](https://gikyapi.com/docs/) when planning real requests.
