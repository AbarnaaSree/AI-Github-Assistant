
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.agent.mcp_agent import GitHubMCPAgent
from src.github_client.client import GitHubClient
from src.traditional_mcp.server import mcp as traditional_server
from src.code_mode.server import mcp as code_mode_server


OWNER = "AbarnaaSree"
REPO = "AI-Github-Assistant"

app = FastAPI(
    title="GitHub MCP Assistant API",
    description="REST API for the GitHub MCP Assistant",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Persistent activity history
PROJECT_ROOT = Path(__file__).resolve().parents[2]
ACTIVITY_FILE = PROJECT_ROOT / "data" / "activity_history.json"


def load_activity_history():
    if not ACTIVITY_FILE.exists():
        return []

    try:
        with ACTIVITY_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return []


def save_activity_history(activities):
    ACTIVITY_FILE.parent.mkdir(parents=True, exist_ok=True)

    with ACTIVITY_FILE.open("w", encoding="utf-8") as file:
        json.dump(activities[:50], file, indent=2)


activity_history = load_activity_history()


class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=2000)
    mode: Literal["traditional", "code_mode"] = "traditional"


@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "application": "GitHub MCP Assistant",
    }


@app.get("/api/dashboard")
def dashboard():
    try:
        with GitHubClient() as client:
            repository = client.get_repository(OWNER, REPO)
            commits = client.get_commits(
                OWNER, REPO, per_page=5
            )
            issues = client.list_issues(
                OWNER, REPO, state="open", per_page=10
            )

        recent_commits = [
            {
                "sha": commit.get("sha", "")[:7],
                "message": commit.get("message", "").split("\n")[0],
                "author": commit.get("author", "Unknown"),
                "url": commit.get("url"),
            }
            for commit in commits
        ]

        return {
            "repository": {
                "name": repository.get("full_name"),
                "description": repository.get("description"),
                "url": repository.get("html_url"),
                "language": repository.get("language"),
                "stars": repository.get("stargazers_count", 0),
                "forks": repository.get("forks_count", 0),
                "open_issues": repository.get(
                    "open_issues_count", 0
                ),
            },
            "recent_commits": recent_commits,
            "recent_issues": issues,
            "commit_count_returned": len(commits),
        }

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Could not retrieve GitHub dashboard data: {exc}",
        )


@app.post("/api/chat")
async def chat(request: ChatRequest):
    prompt = request.prompt.strip()

    if not prompt:
        raise HTTPException(
            status_code=400,
            detail="Please enter a question.",
        )

    server = (
        traditional_server
        if request.mode == "traditional"
        else code_mode_server
    )

    agent = None
    metrics = {}

    activity = {
        "prompt": prompt,
        "mode": request.mode,
        "response": None,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": "failed",
        "error_message": None,
        "metrics": {},
    }

    try:
        agent = GitHubMCPAgent(server)

        response = await agent.run(prompt)
        metrics = agent.last_run_metrics.copy()

        activity.update({
            "response": response,
            "status": "success",
            "metrics": metrics,
        })

        activity_history.insert(0, activity)
        del activity_history[50:]
        save_activity_history(activity_history)

        return {
            "success": True,
            "mode": request.mode,
            "response": response,
            "metrics": metrics,
        }

    except Exception as exc:
        if agent is not None:
            metrics = agent.last_run_metrics.copy()

        message = str(exc)

        if (
            getattr(exc, "status_code", None) == 429
            or "rate limit" in message.lower()
            or "429" in message
        ):
            error_message = (
                "The AI provider's rate limit has been reached. "
                "Please try again later."
            )
            status_code = 503
        else:
            error_message = (
                "The assistant could not complete your request."
            )
            status_code = 500

        activity.update({
            "status": "failed",
            "error_message": error_message,
            "metrics": metrics,
        })

        activity_history.insert(0, activity)
        del activity_history[50:]
        save_activity_history(activity_history)

        raise HTTPException(
            status_code=status_code,
            detail=error_message,
        )


@app.get("/api/activity")
def get_activity():
    return {
        "count": len(activity_history),
        "activities": activity_history,
    }


@app.get("/api/benchmark")
def get_benchmark():
    results_file = (
        Path(__file__).resolve().parents[2]
        / "benchmarks"
        / "results.csv"
    )

    if not results_file.exists():
        return {
            "count": 0,
            "results": [],
            "summary": {},
            "message": "No benchmark results found yet.",
        }

    try:
        with results_file.open(
            "r",
            newline="",
            encoding="utf-8-sig",
        ) as file:
            rows = list(csv.DictReader(file))

        # Convert CSV values into appropriate data types.
        for row in rows:
            row["success"] = (
                row.get("success", "").strip().lower() == "true"
            )

            for key in (
                "latency_seconds",
                "mcp_tool_calls",
                "tool_successes",
                "tool_errors",
                "llm_rounds",
                "prompt_tokens",
                "completion_tokens",
                "total_tokens",
            ):
                row[key] = float(row.get(key) or 0)

            # Preserve existing classifications.
            # Older CSV files without status are supported too.
            row["status"] = (
                row.get("status") or
                ("success" if row["success"] else "execution_error")
            ).strip().lower()

            row["error_message"] = row.get("error_message", "")

        summary = {}

        for mode in ("traditional", "code_mode"):
            mode_rows = [
                row for row in rows
                if (
                    "traditional"
                    if row["mode"].strip().lower() in (
                        "traditional",
                        "traditional mcp",
                        "traditional_mcp",
                    )
                    else "code_mode"
                    if row["mode"].strip().lower() in (
                        "code mode",
                        "code_mode",
                    )
                    else ""
                ) == mode
            ]

            successful = [
                row for row in mode_rows
                if row["status"] == "success"
            ]

            execution_errors = [
                row for row in mode_rows
                if row["status"] == "execution_error"
            ]

            provider_errors = [
                row for row in mode_rows
                if row["status"] in (
                    "provider_error",
                    "api_error",
                )
            ]

            evaluated_runs = (
                len(successful) + len(execution_errors)
            )

            summary[mode] = {
                "total_runs": len(mode_rows),

                "evaluated_runs": evaluated_runs,

                "successful_runs": len(successful),

                # Provider errors are excluded from the success-rate
                # denominator because those runs were not evaluated.
                "success_rate": (
                    round(
                        len(successful) / evaluated_runs * 100,
                        2,
                    )
                    if evaluated_runs else None
                ),

                "average_latency": (
                    round(
                        sum(
                            row["latency_seconds"]
                            for row in successful
                        ) / len(successful),
                        2,
                    )
                    if successful else 0
                ),

                "average_tokens": (
                    round(
                        sum(
                            row["total_tokens"]
                            for row in successful
                        ) / len(successful),
                        2,
                    )
                    if successful else 0
                ),

                "total_tool_calls": sum(
                    row["mcp_tool_calls"]
                    for row in mode_rows
                ),

                "provider_errors": len(provider_errors),

                # Retained for compatibility with existing frontend code.
                "api_errors": len(provider_errors),

                "execution_errors": len(execution_errors),

                "unevaluated_runs": len(provider_errors),
            }

        return {
            "count": len(rows),
            "results": rows,
            "summary": summary,
        }

    except (OSError, csv.Error, ValueError, KeyError) as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Could not read benchmark results: {exc}",
        )
