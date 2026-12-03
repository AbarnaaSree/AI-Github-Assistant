
from src.github_client.client import GitHubClient
from src.code_mode.validator import (
    validate_operation,
    ValidationError,
)
from src.code_mode.registry import OPERATIONS


class ExecutionError(Exception):
    """Raised when an operation cannot be executed."""


def execute_operation(
    operation_name: str,
    arguments: dict,
    confirmed: bool = False,
):
    """Validate permissions and execute an allowlisted GitHub operation."""

    # Step 1: Validate operation and arguments.
    validated = validate_operation(operation_name, arguments)

    operation = OPERATIONS[operation_name]
    permission = operation["permission"]

    # Step 2: Protect write operations.
    if permission == "write" and not confirmed:
        raise PermissionError(
            f"'{operation_name}' requires explicit user confirmation."
        )

    # Step 3: Execute only predefined operations.
    with GitHubClient() as github:

        if operation_name == "search_repositories":
            return github.search_repositories(**validated)

        elif operation_name == "get_repository":
            return github.get_repository(**validated)

        elif operation_name == "list_issues":
            return github.list_issues(**validated)

        elif operation_name == "get_issue":
            return github.get_issue(**validated)

        elif operation_name == "list_pull_requests":
            return github.list_pull_requests(**validated)

        elif operation_name == "get_commits":
            return github.get_commits(**validated)

        elif operation_name == "get_contributors":
            return github.get_contributors(**validated)

        elif operation_name == "create_issue":
            return github.create_issue(
                **validated,
                confirm=True,
            )

    raise ExecutionError(
        f"No executor is implemented for '{operation_name}'."
    )
