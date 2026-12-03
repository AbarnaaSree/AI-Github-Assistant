
import asyncio
from fastmcp import Client

from src.agent.tool_adapter import convert_mcp_tools
from src.traditional_mcp.server import mcp as traditional_mcp
from src.code_mode.server import mcp as code_mode_mcp


async def inspect_server(name, server):
    print(f"\n{'=' * 50}")
    print(name)
    print("=" * 50)

    async with Client(server) as client:
        mcp_tools = await client.list_tools()
        openai_tools = convert_mcp_tools(mcp_tools)

        for tool in openai_tools:
            function = tool["function"]
            print(f"\nFunction: {function['name']}")
            print(f"Description: {function['description']}")
            print(f"Parameters: {function['parameters']}")


async def main():
    await inspect_server("TRADITIONAL MCP", traditional_mcp)
    await inspect_server("CODE MODE MCP", code_mode_mcp)


if __name__ == "__main__":
    asyncio.run(main())
