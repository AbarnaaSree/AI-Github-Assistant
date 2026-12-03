
from src.code_mode.validator import (
    validate_operation,
    ValidationError,
)


def test_valid_repository_arguments():
    result = validate_operation(
        "get_repository",
        {"owner": "AbarnaaSree", "repo": "AI-Github-Assistant"},
    )

    assert result["owner"] == "AbarnaaSree"
    assert result["repo"] == "AI-Github-Assistant"


def test_default_arguments():
    result = validate_operation(
        "list_issues",
        {"owner": "AbarnaaSree", "repo": "AI-Github-Assistant"},
    )

    assert result["state"] == "open"
    assert result["per_page"] == 10


def test_unknown_operation():
    try:
        validate_operation("delete_repository", {})
        assert False, "Expected ValidationError"
    except ValidationError:
        pass


def test_missing_required_argument():
    try:
        validate_operation("get_repository", {"owner": "AbarnaaSree"})
        assert False, "Expected ValidationError"
    except ValidationError:
        pass


def test_invalid_per_page():
    try:
        validate_operation(
            "get_commits",
            {
                "owner": "AbarnaaSree",
                "repo": "AI-Github-Assistant",
                "per_page": 500,
            },
        )
        assert False, "Expected ValidationError"
    except ValidationError:
        pass


def test_unexpected_argument():
    try:
        validate_operation(
            "get_repository",
            {
                "owner": "AbarnaaSree",
                "repo": "AI-Github-Assistant",
                "delete": True,
            },
        )
        assert False, "Expected ValidationError"
    except ValidationError:
        pass
