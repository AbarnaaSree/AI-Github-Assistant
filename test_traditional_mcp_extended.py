
import asyncio

from fastmcp import Client
from src.traditional_mcp.server import mcp

OWNER = "AbarnaaSree"
REPO = "AI-Github-Assistant"


async def main():
    async with Client(mcp) as client:

        print("--- MCP CLIENT CONNECTED ---")

        # List issues
        result = await client.call_tool(
            "list_issues",
            {"owner": OWNER, "repo": REPO},
        )

        issues = result.data["issues"]
        print("\nIssues:", result.data["count"])

        if issues:
            result = await client.call_tool(
                "get_issue",
                {
                    "owner": OWNER,
                    "repo": REPO,
                    "issue_number": issues[0]["number"],
                },
            )
            print("Issue details:", result.data["title"])
        else:
            print("Get issue: skipped (no issues available)")

        # List pull requests
        result = await client.call_tool(
            "get_commits",
            {"owner": OWNER, "repo": REPO, "per_page": 3},
        )
        print("\nRecent commits:", result.data["count"])

        for commit in result.data["commits"]:
            print("-", commit["message"].splitlines()[0])

        # Recent commits
        result = await client.call_tool(
            "get_commits",
            {"owner": OWNER, "repo": REPO, "per_page": 3},
        )
        print("\nRecent commits:", len(result.data))
        for commit in result.data["commits"]:
            print("-", commit["message"].splitlines()[0])

        # Contributors
        result = await client.call_tool(
            "get_contributors",
            {"owner": OWNER, "repo": REPO},
        )
        print("\nContributors:", result.data["count"])

        for contributor in result.data["contributors"]:
            print("-", contributor["username"])


if __name__ == "__main__":
    asyncio.run(main())
