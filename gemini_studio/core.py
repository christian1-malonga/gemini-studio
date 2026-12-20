"""Thin, testable layer over the Google Gen AI SDK.

The Streamlit pages only call these functions, so the logic can be tested with a fake client."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any, Iterator

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
SYSTEM_INSTRUCTION = "You are a helpful, accurate assistant. Answer clearly and concisely; use Markdown when it helps."


def api_key() -> str:
    return os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or ""


def make_client(key: str | None = None):
    """A real Gemini client.  Raises ValueError when no key is available."""
    key = key or api_key()
    if not key:
        raise ValueError("No API key: set GEMINI_API_KEY in .env or paste a key in the sidebar.")
    from google import genai  # imported lazily so tests do not need the SDK

    return genai.Client(api_key=key)


def _config(temperature: float) -> dict[str, Any]:
    return {"system_instruction": SYSTEM_INSTRUCTION, "temperature": temperature}


def ask(client, question: str, *, model: str = DEFAULT_MODEL, temperature: float = 0.4) -> str:
    """One-shot question answering."""
    question = question.strip()
    if not question:
        raise ValueError("Please type a question.")
    response = client.models.generate_content(model=model, contents=question, config=_config(temperature))
    return response.text or ""


@dataclass
class ChatSession:
    """Conversation history in the API's own format; the whole history is sent at each turn."""

    turns: list[dict[str, Any]] = field(default_factory=list)
    max_turns: int = 40

    def stream_reply(self, client, message: str, *, model: str = DEFAULT_MODEL, temperature: float = 0.7) -> Iterator[str]:
        message = message.strip()
        if not message:
            return
        self.turns.append({"role": "user", "parts": [{"text": message}]})
        self.turns = self.turns[-self.max_turns:]
        reply = []
        for chunk in client.models.generate_content_stream(model=model, contents=self.turns, config=_config(temperature)):
            text = getattr(chunk, "text", None)
            if text:
                reply.append(text)
                yield text
        self.turns.append({"role": "model", "parts": [{"text": "".join(reply)}]})

    def messages(self) -> list[tuple[str, str]]:
        return [("user" if turn["role"] == "user" else "assistant", turn["parts"][0]["text"]) for turn in self.turns]

    def clear(self) -> None:
        self.turns.clear()


def describe_image(client, image, prompt: str = "", *, model: str = DEFAULT_MODEL) -> str:
    """Describe or answer a question about a PIL image."""
    prompt = prompt.strip() or "Describe this image in detail: the main subject, notable details, any text, and the overall context."
    response = client.models.generate_content(model=model, contents=[image, prompt], config=_config(0.4))
    return response.text or ""
