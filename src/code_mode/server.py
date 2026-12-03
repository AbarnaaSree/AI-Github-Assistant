
from fastmcp import FastMCP

from src.code_mode.registry import search_operations
from src.code_mode.executor import execute_operation
from src.code_mode.validator import ValidationError


mcp = FastMCP("GitHub Code Mode MCP Server")


@mcp.tool
def search(query: str = "") -> dict:
    """Discover available GitHub operations and their schemas."""

    operations = search_operations(query)

    return {
        "count": len(operations),
        "operations": operations,
    }


@mcp.tool
def execute(operation_name: str, arguments: dict) -> dict:
    """Execute an allowlisted GitHub operation."""

    try:
        result = execute_operation(
            operation_name,
            arguments,
        )

        return {
            "status": "success",
            "result": result,
        }

    except PermissionError as exc:
        return {
            "status": "confirmation_required",
            "message": str(exc),
        }

    except ValidationError as exc:
        return {
            "status": "validation_error",
            "message": str(exc),
        }


if __name__ == "__main__":
    mcp.run()
