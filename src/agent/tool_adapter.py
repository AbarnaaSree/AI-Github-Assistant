
def convert_mcp_tools(mcp_tools: list) -> list[dict]:
    """Convert FastMCP tools into OpenAI-compatible function tools."""

    converted_tools = []

    for tool in mcp_tools:
        converted_tools.append({
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool.input_schema,
            },
        })

    return converted_tools
