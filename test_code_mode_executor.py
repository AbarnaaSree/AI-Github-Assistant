
import pytest

from src.code_mode.executor import execute_operation


def test_unknown_operation_is_rejected():
    with pytest.raises(Exception):
        execute_operation("delete_repository", {})


def test_issue_creation_requires_confirmation():
    with pytest.raises(PermissionError):
        execute_operation(
            "create_issue",
            {
                "owner": "AbarnaaSree",
                "repo": "AI-Github-Assistant",
                "title": "Test issue",
            },
        )


def test_issue_creation_rejects_empty_title():
    with pytest.raises(Exception):
        execute_operation(
            "create_issue",
            {
                "owner": "AbarnaaSree",
                "repo": "AI-Github-Assistant",
                "title": "   ",
            },
            confirmed=True,
        )


def test_invalid_arguments_are_rejected():
    with pytest.raises(Exception):
        execute_operation(
            "get_repository",
            {
                "owner": "AbarnaaSree",
                "repo": "AI-Github-Assistant",
                "unexpected": True,
            },
        )
