"""OpenAI-compatible chat client using requests."""

from __future__ import annotations

import requests

from .config import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL


class AIChatClient:
    """Maintains conversation context and calls a chat-completions endpoint."""

    def __init__(self) -> None:
        self.messages: list[dict[str, str]] = [
            {
                "role": "system",
                "content": (
                    "You are a helpful desktop voice assistant. Keep spoken "
                    "answers concise, practical, and friendly."
                ),
            }
        ]

    def ask(self, prompt: str) -> str:
        if not OPENAI_API_KEY:
            return (
                "AI chat is not configured. Set OPENAI_API_KEY, and optionally "
                "OPENAI_BASE_URL and OPENAI_MODEL."
            )

        self.messages.append({"role": "user", "content": prompt})
        url = f"{OPENAI_BASE_URL.rstrip('/')}/chat/completions"
        payload = {"model": OPENAI_MODEL, "messages": self.messages, "temperature": 0.4}
        headers = {"Authorization": f"Bearer {OPENAI_API_KEY}"}

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            answer = response.json()["choices"][0]["message"]["content"].strip()
        except Exception as exc:
            answer = f"I could not reach the AI chat service: {exc}"

        self.messages.append({"role": "assistant", "content": answer})
        self.messages = self.messages[-12:]
        return answer

