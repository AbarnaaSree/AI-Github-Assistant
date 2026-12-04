
import asyncio
import csv
import statistics
from pathlib import Path

from src.agent.mcp_agent import GitHubMCPAgent
from src.traditional_mcp.server import mcp as traditional_server
from src.code_mode.server import mcp as code_mode_server


OWNER = "AbarnaaSree"
REPO = "AI-Github-Assistant"

REPETITIONS = 3

TASKS = [
    {
        "name": "repository_details",
        "prompt": f"Show the repository details of {OWNER}/{REPO}",
    },
    {
        "name": "recent_commits",
        "prompt": f"List the recent commits in {OWNER}/{REPO}",
    },
    {
        "name": "list_issues",
        "prompt": f"List open issues in {OWNER}/{REPO}",
    },
]

# Run Code Mode first so it isn't disadvantaged by
# Traditional MCP consuming the available free-model quota.
MODES = [
    ("Code Mode", code_mode_server),
    ("Traditional MCP", traditional_server),
]

FIELDNAMES = [
    "mode",
    "task",
    "repetition",
    "success",
    "status",
    "error_message",
    "latency_seconds",
    "mcp_tool_calls",
    "tool_successes",
    "tool_errors",
    "llm_rounds",
    "prompt_tokens",
    "completion_tokens",
    "total_tokens",
]


def classify_error(exc):
    status_code = getattr(exc, "status_code", None)
    message = str(exc).lower()
    exception_module = type(exc).__module__

    # Errors originating from the OpenRouter/OpenAI client.
    if exception_module.startswith("openai"):
        return "provider_error"

    # Provider authentication, quota, timeout and server errors.
    if status_code in {401, 403, 408, 409, 429}:
        return "provider_error"

    if status_code is not None and status_code >= 500:
        return "provider_error"

    if any(term in message for term in [
        "openrouter",
        "rate limit",
        "insufficient_quota",
        "openrouter_api_key",
    ]):
        return "provider_error"

    return "execution_error"


def get_metrics(agent):
    metrics = getattr(agent, "last_run_metrics", {}) or {}

    return {
        "latency_seconds": metrics.get("latency_seconds", 0),
        "mcp_tool_calls": metrics.get("mcp_tool_calls", 0),
        "tool_successes": metrics.get("tool_successes", 0),
        "tool_errors": metrics.get("tool_errors", 0),
        "llm_rounds": metrics.get("llm_rounds", 0),
        "prompt_tokens": metrics.get("prompt_tokens", 0),
        "completion_tokens": metrics.get("completion_tokens", 0),
        "total_tokens": metrics.get("total_tokens", 0),
    }


async def run_benchmark():
    results = []

    total_runs = len(MODES) * len(TASKS) * REPETITIONS
    current_run = 0

    for mode_name, server in MODES:
        print(f"\n{'=' * 55}")
        print(f"Running: {mode_name}")
        print(f"{'=' * 55}")

        for task in TASKS:
            for repetition in range(1, REPETITIONS + 1):
                current_run += 1

                print(
                    f"\n[{current_run}/{total_runs}] "
                    f"{task['name']} - Run "
                    f"{repetition}/{REPETITIONS}"
                )

                agent = None

                try:
                    agent = GitHubMCPAgent(server)

                    response = await agent.run(task["prompt"])
                    metrics = get_metrics(agent)

                    success = (
                        metrics["tool_successes"] > 0
                        and metrics["tool_errors"] == 0
                    )

                    row = {
                        "mode": mode_name,
                        "task": task["name"],
                        "repetition": repetition,
                        "success": success,
                        "status": (
                            "success" if success else "execution_error"
                        ),
                        "error_message": "",
                        **metrics,
                    }

                    results.append(row)

                    print(f"Success: {success}")
                    print(f"Latency: {metrics['latency_seconds']} seconds")
                    print(f"MCP calls: {metrics['mcp_tool_calls']}")
                    print(f"Total tokens: {metrics['total_tokens']}")
                    print(f"Response preview: {response[:200]}")

                except Exception as exc:
                    status = classify_error(exc)
                    metrics = get_metrics(agent) if agent else {}

                    row = {
                        "mode": mode_name,
                        "task": task["name"],
                        "repetition": repetition,
                        "success": False,
                        "status": status,
                        "error_message": (
                            f"{type(exc).__name__}: {str(exc)}"
                        ),
                        "latency_seconds": metrics.get(
                            "latency_seconds", 0
                        ),
                        "mcp_tool_calls": metrics.get(
                            "mcp_tool_calls", 0
                        ),
                        "tool_successes": metrics.get(
                            "tool_successes", 0
                        ),
                        "tool_errors": metrics.get("tool_errors", 0),
                        "llm_rounds": metrics.get("llm_rounds", 0),
                        "prompt_tokens": metrics.get("prompt_tokens", 0),
                        "completion_tokens": metrics.get(
                            "completion_tokens", 0
                        ),
                        "total_tokens": metrics.get("total_tokens", 0),
                    }

                    results.append(row)

                    print(f"Status: {status}")
                    print(f"Error: {exc}")

    output_file = Path(__file__).parent / "results.csv"

    with output_file.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(results)

    print(f"\nResults saved to: {output_file}")

    print_summary(results)


def print_summary(results):
    print("\n" + "=" * 65)
    print("BENCHMARK SUMMARY")
    print("=" * 65)

    for mode_name, _ in MODES:
        mode_results = [
            row for row in results
            if row["mode"] == mode_name
        ]

        successful = [
            row for row in mode_results
            if row["status"] == "success"
        ]

        provider_errors = [
            row for row in mode_results
            if row["status"] == "provider_error"
        ]

        execution_errors = [
            row for row in mode_results
            if row["status"] == "execution_error"
        ]

        latencies = [
            row["latency_seconds"]
            for row in successful
        ]

        token_values = [
            row["total_tokens"]
            for row in successful
            if row["total_tokens"] > 0
        ]

        print(f"\n{mode_name}")
        print("-" * 40)
        print(f"Successful tasks: {len(successful)}/{len(mode_results)}")
        print(f"Provider errors: {len(provider_errors)}")
        print(f"Execution errors: {len(execution_errors)}")

        if latencies:
            print(
                f"Average latency: "
                f"{statistics.mean(latencies):.2f} seconds"
            )
            print(
                f"Median latency: "
                f"{statistics.median(latencies):.2f} seconds"
            )

        if token_values:
            print(
                f"Average reported tokens: "
                f"{statistics.mean(token_values):.2f}"
            )

        print(
            f"Total MCP calls: "
            f"{sum(row['mcp_tool_calls'] for row in mode_results)}"
        )


if __name__ == "__main__":
    asyncio.run(run_benchmark())
