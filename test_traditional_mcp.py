import asyncio

from fastmcp import Client
from src.traditional_mcp.server import mcp


async def main():
    async with Client(mcp) as client:

        print("\n--- MCP CLIENT CONNECTED ---")

        tools = await client.list_tools()

        print("\nAvailable MCP tools:")
        for tool in tools:
            print(f"- {tool.name}")

        print("\n--- TESTING SEARCH TOOL ---")

        result = await client.call_tool(
            "search_repositories",
            {
                "query": "fastmcp",
                "per_page": 3,
            },
        )

        print(result)

        print("\n--- TESTING REPOSITORY DETAILS TOOL ---")

        result = await client.call_tool(
            "get_repository",
            {
                "owner": "octocat",
                "repo": "Hello-World",
            },
        )

        print(result)


if __name__ == "__main__":
    asyncio.run(main())
