
import asyncio

from src.agent.mcp_agent import GitHubMCPAgent
from src.traditional_mcp.server import mcp as traditional_mcp
from src.code_mode.server import mcp as code_mode_mcp


async def main():
    print("\n===================================")
    print("       AI GITHUB MCP ASSISTANT")
    print("===================================")
    print("1. Traditional MCP (7 tools)")
    print("2. Code Mode MCP (2 tools)")

    choice = input("\nSelect MCP mode (1 or 2): ").strip()

    if choice == "1":
        server = traditional_mcp
        print("\nTraditional MCP selected.")

    elif choice == "2":
        server = code_mode_mcp
        print("\nCode Mode MCP selected.")

    else:
        print("Invalid selection.")
        return

    print("\nAsk a GitHub question. Type 'exit' to quit.")

    while True:
        prompt = input("\nYou: ").strip()

        if prompt.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        if not prompt:
            continue

        try:
            agent = GitHubMCPAgent(server)
            response = await agent.run(prompt)
            print(f"\nAssistant: {response}")

        except Exception as exc:
            print(f"\nError: {exc}")


if __name__ == "__main__":
    asyncio.run(main())
