from src.github_client.client import GitHubClient


def main():
    with GitHubClient() as github:

        print("\n--- SEARCHING GITHUB REPOSITORIES ---")

        results = github.search_repositories(
            "fastmcp",
            per_page=5,
        )

        print(f"Total matching repositories: {results['total_count']}")

        for repo in results["items"]:
            print(f"\nName: {repo['full_name']}")
            print(f"Stars: {repo['stargazers_count']}")
            print(f"URL: {repo['html_url']}")

        print("\n--- GETTING REPOSITORY DETAILS ---")

        repo = github.get_repository(
            "octocat",
            "Hello-World",
        )

        print(f"Repository: {repo['full_name']}")
        print(f"Description: {repo['description']}")
        print(f"Language: {repo['language']}")
        print(f"Stars: {repo['stargazers_count']}")
        print(f"URL: {repo['html_url']}")


if __name__ == "__main__":
    main()
