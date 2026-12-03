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

    def close(self):
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
