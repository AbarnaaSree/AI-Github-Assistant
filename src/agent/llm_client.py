
import os

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


class OpenRouterClient:
    def __init__(self):
        api_key = os.getenv("OPENROUTER_API_KEY")
        self.model = os.getenv(
            "OPENROUTER_MODEL",
            "openrouter/free",
        )

        if not api_key:
            raise ValueError(
                "OPENROUTER_API_KEY is missing from .env"
            )

        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
            timeout=60.0,
        )


    def complete(self, messages: list[dict], tools: list[dict] | None = None):
        """Return the complete OpenRouter response, including tool calls."""

        request = {
            "model": self.model,
            "messages": messages,
        }

        if tools:
            request["tools"] = tools
            request["tool_choice"] = "auto"

        return self.client.chat.completions.create(**request)

    def chat(self, messages: list[dict]) -> str:
        response = self.complete(messages)
        content = response.choices[0].message.content

        if not content:
            raise RuntimeError("The AI returned an empty response.")

        return content


    def close(self):
        self.client.close()
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
