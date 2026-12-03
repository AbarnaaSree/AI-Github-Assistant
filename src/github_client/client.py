import os

import httpx
from dotenv import load_dotenv

load_dotenv()


class GitHubAPIError(Exception):
    """Raised when the GitHub API returns an error."""


class GitHubClient:
    BASE_URL = "https://api.github.com"

    def __init__(self, token: str | None = None):
        self.token = token or os.getenv("GITHUB_TOKEN")

        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }

        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        self.client = httpx.Client(
            base_url=self.BASE_URL,
            headers=headers,
            timeout=20.0,
        )

    def _request(self, method: str, endpoint: str, **kwargs):
        try:
            response = self.client.request(
                method,
                endpoint,
                **kwargs,
            )
            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError as exc:
            try:
                message = exc.response.json().get(
                    "message", exc.response.text
                )
            except ValueError:
                message = exc.response.text

            raise GitHubAPIError(
                f"GitHub API error {exc.response.status_code}: {message}"
            ) from exc

        except httpx.RequestError as exc:
            raise GitHubAPIError(
                f"GitHub connection failed: {exc}"
            ) from exc

    def search_repositories(
        self,
        query: str,
        per_page: int = 5,
    ) -> dict:
        if not query.strip():
            raise ValueError("Search query cannot be empty.")

        if not 1 <= per_page <= 100:
            raise ValueError("per_page must be between 1 and 100.")

        return self._request(
            "GET",
            "/search/repositories",
            params={
                "q": query,
                "per_page": per_page,
            },
        )

    def get_repository(self, owner: str, repo: str) -> dict:
        if not owner.strip() or not repo.strip():
            raise ValueError("Owner and repository name are required.")

        return self._request(
            "GET",
            f"/repos/{owner}/{repo}",
        )

    def list_issues(
        self, owner: str, repo: str,
        state: str = "open", per_page: int = 10
    ) -> list:
        """List repository issues, excluding pull requests."""
        if state not in {"open", "closed", "all"}:
            raise ValueError("Invalid issue state.")
        if not 1 <= per_page <= 100:
            raise ValueError("per_page must be between 1 and 100.")

        results = self._request(
            "GET", f"/repos/{owner}/{repo}/issues",
            params={"state": state, "per_page": per_page},
        )
        return [
            {
                "number": item["number"],
                "title": item["title"],
                "state": item["state"],
                "url": item["html_url"],
                "user": item["user"]["login"],
            }
            for item in results
            if "pull_request" not in item
        ]

    def get_issue(self, owner: str, repo: str, issue_number: int) -> dict:
        """Get details of a specific issue."""
        if issue_number < 1:
            raise ValueError("Issue number must be positive.")

        item = self._request(
            "GET", f"/repos/{owner}/{repo}/issues/{issue_number}"
        )
        return {
            "number": item["number"],
            "title": item["title"],
            "body": item["body"],
            "state": item["state"],
            "url": item["html_url"],
            "user": item["user"]["login"],
        }

    def list_pull_requests(
        self, owner: str, repo: str,
        state: str = "open", per_page: int = 10
    ) -> list:
        """List repository pull requests."""
        if state not in {"open", "closed", "all"}:
            raise ValueError("Invalid pull request state.")
        if not 1 <= per_page <= 100:
            raise ValueError("per_page must be between 1 and 100.")

        results = self._request(
            "GET", f"/repos/{owner}/{repo}/pulls",
            params={"state": state, "per_page": per_page},
        )
        return [
            {
                "number": item["number"],
                "title": item["title"],
                "state": item["state"],
                "url": item["html_url"],
                "user": item["user"]["login"],
            }
            for item in results
        ]

    def get_commits(
        self, owner: str, repo: str, per_page: int = 10
    ) -> list:
        """Get recent repository commits."""
        if not 1 <= per_page <= 100:
            raise ValueError("per_page must be between 1 and 100.")

        results = self._request(
            "GET", f"/repos/{owner}/{repo}/commits",
            params={"per_page": per_page},
        )
        return [
            {
                "sha": item["sha"],
                "message": item["commit"]["message"],
                "author": item["commit"]["author"]["name"],
                "url": item["html_url"],
            }
            for item in results
        ]

    def get_contributors(
        self, owner: str, repo: str, per_page: int = 10
    ) -> list:
        """Get repository contributors."""
        if not 1 <= per_page <= 100:
            raise ValueError("per_page must be between 1 and 100.")

        results = self._request(
            "GET", f"/repos/{owner}/{repo}/contributors",
            params={"per_page": per_page},
        )
        return [
            {
                "username": item["login"],
                "contributions": item["contributions"],
                "profile": item["html_url"],
            }
            for item in results
        ]

    def create_issue(
        self, owner: str, repo: str, title: str,
        body: str = "", confirm: bool = False
    ) -> dict:
        """Create an issue only after explicit confirmation."""
        if not confirm:
            raise PermissionError(
                "Issue creation requires explicit confirmation."
            )
        if not title.strip():
            raise ValueError("Issue title cannot be empty.")

        result = self._request(
            "POST",
            f"/repos/{owner}/{repo}/issues",
            json={"title": title, "body": body},
        )
        return {
            "number": result["number"],
            "title": result["title"],
            "url": result["html_url"],
            "state": result["state"],
        }

    def close(self):
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
