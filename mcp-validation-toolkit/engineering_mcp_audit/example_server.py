"""Real MCP SDK server with a synthetic, side-effect-free tool."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("portfolio-fixture")


@server.tool()
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b


if __name__ == "__main__":
    server.run(transport="stdio")
