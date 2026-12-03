
import json
import time

from fastmcp import Client

from src.agent.llm_client import OpenRouterClient
from src.agent.tool_adapter import convert_mcp_tools


SYSTEM_PROMPT = """
You are a GitHub assistant.

Use the available MCP tools to answer GitHub-related questions.
Only use the tools provided to you.
Never invent GitHub data or claim an operation succeeded without
a successful tool result.

IMPORTANT SAFETY RULES:
- Never approve your own write operations.
- If an operation returns confirmation_required, explain that
  explicit user approval is needed.
- Never claim an issue was created unless GitHub confirms success.
- Do not execute arbitrary code or shell commands.
- Keep responses clear and concise.
"""


def serialize_result(result) -> str:
    """Convert an MCP result into text for the LLM."""

    structured = getattr(result, "structuredContent", None)
    if structured is None:
        structured = getattr(result, "structured_content", None)

    if structured is not None:
        return json.dumps(structured, default=str)

    data = getattr(result, "data", None)
    if data is not None:
        return json.dumps(data, default=str)

    content = getattr(result, "content", None)
    if content:
        parts = [
            item.text if hasattr(item, "text") else str(item)
            for item in content
        ]
        return "\n".join(parts)

    return str(result)


class GitHubMCPAgent:

    def __init__(self, server):
        self.server = server
        self.llm = OpenRouterClient()

        self.last_run_metrics = {}

    async def run(self, user_prompt: str) -> str:

        start_time = time.perf_counter()

        self.last_run_metrics = {
            "latency_seconds": 0.0,
            "mcp_tool_calls": 0,
            "tool_successes": 0,
            "tool_errors": 0,
            "llm_rounds": 0,
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        }

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ]

        try:
            async with Client(self.server) as mcp_client:

                mcp_tools = await mcp_client.list_tools()
                openai_tools = convert_mcp_tools(mcp_tools)

                # Limit tool-calling rounds to avoid infinite loops.
                for round_number in range(5):

                    response = self.llm.complete(
                        messages,
                        tools=openai_tools,
                    )

                    self.last_run_metrics["llm_rounds"] += 1

                    # Collect token usage when provided by the model.
                    usage = getattr(response, "usage", None)

                    if usage is not None:
                        self.last_run_metrics["prompt_tokens"] += (
                            getattr(usage, "prompt_tokens", 0) or 0
                        )
                        self.last_run_metrics["completion_tokens"] += (
                            getattr(usage, "completion_tokens", 0) or 0
                        )
                        self.last_run_metrics["total_tokens"] += (
                            getattr(usage, "total_tokens", 0) or 0
                        )

                    assistant_message = response.choices[0].message
                    tool_calls = assistant_message.tool_calls

                    if not tool_calls:
                        return assistant_message.content or (
                            "The AI returned an empty response."
                        )

                    messages.append({
                        "role": "assistant",
                        "content": assistant_message.content,
                        "tool_calls": [
                            {
                                "id": call.id,
                                "type": "function",
                                "function": {
                                    "name": call.function.name,
                                    "arguments": call.function.arguments,
                                },
                            }
                            for call in tool_calls
                        ],
                    })

                    for call in tool_calls:

                        try:
                            arguments = json.loads(
                                call.function.arguments
                            )

                            self.last_run_metrics["mcp_tool_calls"] += 1

                            result = await mcp_client.call_tool(
                                call.function.name,
                                arguments,
                            )

                            tool_output = serialize_result(result)

                            structured = getattr(
                                result, "structuredContent", None
                            )

                            if structured is None:
                                structured = getattr(
                                    result, "structured_content", None
                                )

                            result_status = (
                                structured.get("status")
                                if isinstance(structured, dict)
                                else None
                            )

                            is_error = (
                                getattr(result, "isError", False)
                                or result_status in {
                                    "error",
                                    "validation_error",
                                }
                            )

                            if is_error:
                                self.last_run_metrics["tool_errors"] += 1
                            else:
                                self.last_run_metrics["tool_successes"] += 1

                        except Exception as exc:
                            self.last_run_metrics["tool_errors"] += 1

                            tool_output = json.dumps({
                                "status": "error",
                                "message": str(exc),
                            })

                        messages.append({
                            "role": "tool",
                            "tool_call_id": call.id,
                            "content": tool_output,
                        })

                return "The agent reached its maximum tool-call limit."

        finally:
            self.last_run_metrics["latency_seconds"] = round(
                time.perf_counter() - start_time, 3
            )
            self.llm.close()
