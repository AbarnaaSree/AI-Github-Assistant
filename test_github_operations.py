
from src.github_client.client import GitHubClient

OWNER = "AbarnaaSree"
REPO = "AI-Github-Assistant"


def main():
    with GitHubClient() as github:

        print("\n--- ISSUES ---")
        issues = github.list_issues(OWNER, REPO)
        print("Issues found:", len(issues))

        if issues:
            issue = github.get_issue(
                OWNER, REPO, issues[0]["number"]
            )
            print("First issue:", issue["title"])
        else:
            print("No issues available to inspect.")

        print("\n--- PULL REQUESTS ---")
        prs = github.list_pull_requests(OWNER, REPO)
        print("Pull requests found:", len(prs))

        print("\n--- RECENT COMMITS ---")
        commits = github.get_commits(OWNER, REPO)
        print("Commits found:", len(commits))

        for commit in commits[:3]:
            print("-", commit["message"].splitlines()[0])

        print("\n--- CONTRIBUTORS ---")
        contributors = github.get_contributors(OWNER, REPO)
        print("Contributors found:", len(contributors))

        for contributor in contributors[:3]:
            print(
                f"- {contributor['username']}: "
                f"{contributor['contributions']} contributions"
            )

        print("\n--- ISSUE CREATION SAFETY ---")
        try:
            github.create_issue(
                OWNER,
                REPO,
                "Test issue",
                "Testing safety",
                confirm=False,
            )
        except PermissionError as exc:
            print("PASS:", exc)


if __name__ == "__main__":
    main()
