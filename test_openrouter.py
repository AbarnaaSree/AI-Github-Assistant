
from src.agent.llm_client import OpenRouterClient


def main():
    print("Connecting to OpenRouter...")

    with OpenRouterClient() as client:
        response = client.chat([
            {
                "role": "system",
                "content": (
                    "You are a helpful GitHub assistant. "
                    "Keep responses concise."
                ),
            },
            {
                "role": "user",
                "content": (
                    "Explain what MCP means in software "
                    "development in two sentences."
                ),
            },
        ])

        print("\nAI Response:")
        print(response)


if __name__ == "__main__":
    main()
