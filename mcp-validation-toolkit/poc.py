"""Discover and invoke a synthetic MCP server via the installed native SDK."""

import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def inspect_server():
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).with_name("example_server.py"))],
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write, read_timeout_seconds=10) as session:
            init = await session.initialize()
            tools = (await session.list_tools()).tools
            schema = next(t.input_schema for t in tools if t.name == "add")
            success = await session.call_tool("add", {"a": 2, "b": 3})
            error = await session.call_tool("add", {"a": 2})
            return {
                "protocol_version": init.protocol_version,
                "tools": [t.name for t in tools],
                "schema": schema,
                "success": success.model_dump(mode="json", by_alias=True),
                "invalid": error.model_dump(mode="json", by_alias=True),
            }


if __name__ == "__main__":
    print(json.dumps(asyncio.run(inspect_server()), indent=2))
