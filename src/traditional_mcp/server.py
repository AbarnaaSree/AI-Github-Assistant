from fastmcp import FastMCP

from src.github_client.client import GitHubClient

mcp = FastMCP("GitHub Traditional MCP Server")


@mcp.tool
def search_repositories(query: str, per_page: int = 5) -> dict:
    """Search GitHub repositories by keyword."""
    with GitHubClient() as github:
        results = github.search_repositories(query, per_page)

    repositories = [
        {
            "name": repo["full_name"],
            "description": repo["description"],
            "stars": repo["stargazers_count"],
            "language": repo["language"],
            "url": repo["html_url"],
        }
        for repo in results["items"]
    ]

    return {
        "total_count": results["total_count"],
        "repositories": repositories,
    }


@mcp.tool
def get_repository(owner: str, repo: str) -> dict:
    """Get details about a GitHub repository."""
    with GitHubClient() as github:
        result = github.get_repository(owner, repo)

    return {
        "name": result["full_name"],
        "description": result["description"],
        "stars": result["stargazers_count"],
        "language": result["language"],
        "url": result["html_url"],
        "forks": result["forks_count"],
        "open_issues": result["open_issues_count"],
    }


if __name__ == "__main__":
    mcp.run()
