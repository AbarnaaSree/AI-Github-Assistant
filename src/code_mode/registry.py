import re
OPERATIONS = {
    "search_repositories": {
        "description": "Search GitHub repositories.",
        "parameters": {
            "query": {
                "type": "string",
                "required": True,
                "description": "GitHub repository search query.",
            },
            "per_page": {
                "type": "integer",
                "required": False,
                "default": 5,
                "minimum": 1,
                "maximum": 100,
            },
        },
        "permission": "read",
    },
    "get_repository": {
        "description": "Get details of a GitHub repository.",
        "parameters": {
            "owner": {"type": "string", "required": True},
            "repo": {"type": "string", "required": True},
        },
        "permission": "read",
    },
    "list_issues": {
        "description": "List issues in a GitHub repository.",
        "parameters": {
            "owner": {"type": "string", "required": True},
            "repo": {"type": "string", "required": True},
            "state": {
                "type": "string",
                "required": False,
                "default": "open",
                "enum": ["open", "closed", "all"],
            },
            "per_page": {
                "type": "integer",
                "required": False,
                "default": 10,
                "minimum": 1,
                "maximum": 100,
            },
        },
        "permission": "read",
    },
    "get_issue": {
        "description": "Get a specific GitHub issue.",
        "parameters": {
            "owner": {"type": "string", "required": True},
            "repo": {"type": "string", "required": True},
            "issue_number": {
                "type": "integer",
                "required": True,
                "minimum": 1,
            },
        },
        "permission": "read",
    },
    "list_pull_requests": {
        "description": "List pull requests in a repository.",
        "parameters": {
            "owner": {"type": "string", "required": True},
            "repo": {"type": "string", "required": True},
            "state": {
                "type": "string",
                "required": False,
                "default": "open",
                "enum": ["open", "closed", "all"],
            },
            "per_page": {
                "type": "integer",
                "required": False,
                "default": 10,
                "minimum": 1,
                "maximum": 100,
            },
        },
        "permission": "read",
    },
    "get_commits": {
        "description": "Get recent repository commits.",
        "parameters": {
            "owner": {"type": "string", "required": True},
            "repo": {"type": "string", "required": True},
            "per_page": {
                "type": "integer",
                "required": False,
                "default": 10,
                "minimum": 1,
                "maximum": 100,
            },
        },
        "permission": "read",
    },
    "get_contributors": {
        "description": "Get repository contributors.",
        "parameters": {
            "owner": {"type": "string", "required": True},
            "repo": {"type": "string", "required": True},
            "per_page": {
                "type": "integer",
                "required": False,
                "default": 10,
                "minimum": 1,
                "maximum": 100,
            },
        },
        "permission": "read",
    },
    "create_issue": {
        "description": "Create a GitHub issue after explicit user confirmation.",
        "parameters": {
            "owner": {"type": "string", "required": True},
            "repo": {"type": "string", "required": True},
            "title": {"type": "string", "required": True},
            "body": {
                "type": "string",
                "required": False,
                "default": "",
            },
        },
        "permission": "write",
        "requires_confirmation": True,
    },
}



# Natural-language keywords associated with each operation.
OPERATION_KEYWORDS = {
    "search_repositories": [
        "search", "find", "discover", "repositories", "repository",
        "repos", "projects",
    ],
    "get_repository": [
        "get", "show", "view", "details", "information",
        "repository", "repo",
    ],
    "list_issues": [
        "list", "show", "get", "view", "fetch", "retrieve",
        "issues", "issue", "bugs",
    ],
    "get_issue": [
        "get", "show", "view", "details", "specific",
        "issue", "issues",
    ],
    "list_pull_requests": [
        "list", "show", "get", "view", "fetch", "retrieve",
        "pull", "requests", "prs",
    ],
    "get_commits": [
        "list", "show", "get", "fetch", "retrieve",
        "recent", "commits", "commit", "history",
    ],
    "get_contributors": [
        "list", "show", "get", "fetch", "retrieve",
        "contributors", "contributor", "authors",
    ],
    "create_issue": [
        "create", "open", "new", "add", "issue",
        "issues", "ticket",
    ],
}



def search_operations(query: str = "") -> list[dict]:
    """Discover the most relevant allowlisted operations."""

    query_tokens = set(re.findall(r"[a-z0-9]+", query.lower()))

    if not query_tokens:
        return [
            {"name": name, **operation}
            for name, operation in OPERATIONS.items()
            if operation["permission"] == "read"
        ]

    # Write operations require clear creation intent.
    write_intent = {
        "create", "add", "new", "raise", "file"
    }

    allow_writes = bool(query_tokens.intersection(write_intent))

    scored_matches = []

    for name, operation in OPERATIONS.items():

        if operation["permission"] == "write" and not allow_writes:
            continue

        keywords = set(OPERATION_KEYWORDS.get(name, []))

        searchable_text = f"{name} {operation['description']}".lower()
        keywords.update(re.findall(r"[a-z0-9]+", searchable_text))

        score = len(query_tokens.intersection(keywords))

        if score > 0:
            scored_matches.append((score, name, operation))

    if not scored_matches:
        return []

    # Return only operations with the highest relevance score.
    highest_score = max(item[0] for item in scored_matches)

    return [
        {"name": name, **operation}
        for score, name, operation in scored_matches
        if score == highest_score
    ]
