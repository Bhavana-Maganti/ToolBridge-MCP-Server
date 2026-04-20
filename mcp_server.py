"""
ToolBridge MCP server.

Exposes two tools via the Model Context Protocol:
  - get_weather(city)       -> mock weather info
  - list_files(directory)   -> list files in an allowlisted folder

Run:  python mcp_server.py
Test: npx @modelcontextprotocol/inspector python mcp_server.py
"""
import asyncio
import os
from pathlib import Path

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

server = Server("toolbridge")

# Only allow listing inside these directories (security!)
ALLOWED_DIRS = {".", "./data", "./public"}


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="get_weather",
            description="Return a (mocked) current weather report for a given city.",
            inputSchema={
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
            },
        ),
        Tool(
            name="list_files",
            description="List files in an allowlisted directory.",
            inputSchema={
                "type": "object",
                "properties": {"directory": {"type": "string"}},
                "required": ["directory"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name == "get_weather":
        city = arguments.get("city", "").strip()
        if not city:
            return [TextContent(type="text", text="Error: 'city' is required.")]
        # MOCK — real deploy would call a weather API.
        payload = f"Weather in {city}: 28C, partly cloudy, humidity 62%."
        return [TextContent(type="text", text=payload)]

    if name == "list_files":
        directory = arguments.get("directory", ".")
        if directory not in ALLOWED_DIRS:
            return [TextContent(type="text", text=f"Error: '{directory}' not allowed.")]
        p = Path(directory)
        if not p.exists():
            return [TextContent(type="text", text=f"Directory not found: {directory}")]
        files = [f.name for f in p.iterdir() if f.is_file()]
        return [TextContent(type="text", text="\n".join(files) or "(empty)")]

    return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
