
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
            "list_pull_requests",
            {"owner": OWNER, "repo": REPO, "state": "open", "per_page": 3},
        )

        pull_requests = result.data["pull_requests"]
        print("\nOpen pull requests:", result.data["count"])

        for pr in pull_requests:
            print("-", pr["title"])

        # Recent commits
        result = await client.call_tool(
            "get_commits",
            {"owner": OWNER, "repo": REPO, "per_page": 3},
        )

        commits = result.data["commits"]
        print("\nRecent commits:", result.data["count"])

        for commit in commits:
            print("-", commit["message"].splitlines()[0])

        # Contributors
        result = await client.call_tool(
            "get_contributors",
            {"owner": OWNER, "repo": REPO},
        )

        contributors = result.data["contributors"]
        print("\nContributors:", result.data["count"])

        for contributor in contributors:
            print("-", contributor["username"])


if __name__ == "__main__":
    asyncio.run(main())
