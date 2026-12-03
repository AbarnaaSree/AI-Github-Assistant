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

@mcp.tool
def list_issues(
    owner: str,
    repo: str,
    state: str = "open",
    per_page: int = 10,
) -> dict:
    """List issues in a GitHub repository."""
    with GitHubClient() as github:
        issues = github.list_issues(
            owner, repo, state, per_page
        )

    return {
        "count": len(issues),
        "issues": issues,
    }


@mcp.tool
def get_issue(owner: str, repo: str, issue_number: int) -> dict:
    """Get details of a specific GitHub issue."""
    with GitHubClient() as github:
        return github.get_issue(owner, repo, issue_number)


@mcp.tool
def list_pull_requests(
    owner: str,
    repo: str,
    state: str = "open",
    per_page: int = 10,
) -> dict:
    """List pull requests in a GitHub repository."""
    with GitHubClient() as github:
        pull_requests = github.list_pull_requests(
            owner, repo, state, per_page
        )

    return {
        "count": len(pull_requests),
        "pull_requests": pull_requests,
    }


@mcp.tool
def get_commits(
    owner: str,
    repo: str,
    per_page: int = 10,
) -> dict:
    """Get recent commits from a GitHub repository."""
    with GitHubClient() as github:
        commits = github.get_commits(owner, repo, per_page)

    return {
        "count": len(commits),
        "commits": commits,
    }


@mcp.tool
def get_contributors(
    owner: str,
    repo: str,
    per_page: int = 10,
) -> dict:
    """Get contributors to a GitHub repository."""
    with GitHubClient() as github:
        contributors = github.get_contributors(
            owner, repo, per_page
        )

    return {
        "count": len(contributors),
        "contributors": contributors,
    }

if __name__ == "__main__":
    mcp.run()
