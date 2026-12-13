"""Compatibility entrypoint for the packaged synthetic fixture."""

from engineering_mcp_audit.example_server import server

if __name__ == "__main__":
    server.run(transport="stdio")
