
import asyncio

from fastmcp import Client
from src.code_mode.server import mcp


async def main():
    async with Client(mcp) as client:
        print("--- CODE MODE MCP CONNECTED ---")

        tools = await client.list_tools()

        print("\nRegistered tools:")
        for tool in tools:
            print("-", tool.name)

        search_result = await client.call_tool(
            "search",
            {"query": "issue"},
        )

        print("\nIssue operations:")
        print(search_result.data)

        execution_result = await client.call_tool(
            "execute",
            {
                "operation_name": "get_repository",
                "arguments": {
                    "owner": "AbarnaaSree",
                    "repo": "AI-Github-Assistant",
                },
            },
        )

        print("\nRepository execution:")
        print(execution_result.data)


if __name__ == "__main__":
    asyncio.run(main())
