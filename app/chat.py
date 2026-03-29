from __future__ import annotations

import datetime as dt
import json
import os
import pathlib
from typing import Any

import requests

_DEFAULT_BASE_URL = "http://127.0.0.1:11434"
_NO_RESPONSE_MSG = "No response from Ollama."


def _load_default_prompt() -> str:
    path = pathlib.Path(__file__).parent.parent / "resources" / "DEFAULT_SYSTEM_PROMPT"
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        return "You are a helpful local voice assistant."


def is_ollama_online(host: str) -> bool:
    try:
        response = requests.get(f"{host.rstrip('/')}/", timeout=3)
        return response.status_code == 200
    except requests.RequestException:
        return False


def fix_base_url(base_url: str | None) -> str:
    return (base_url or _DEFAULT_BASE_URL).rstrip("/")


class Chat:
    def __init__(self, base_url: str, model_name: str, memories_path: str, system_prompt: str | None = None) -> None:
        self.base_url = fix_base_url(base_url)
        self.model_name = model_name
        self.memories_path = memories_path
        self.conversation_history: list[dict[str, Any]] = [
            {"role": "system", "content": system_prompt or _load_default_prompt()}
        ]
        self._load_memories()

    def _load_memories(self) -> None:
        if not os.path.exists(self.memories_path):
            return
        try:
            with open(self.memories_path, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, list):
                self.conversation_history = loaded
        except (json.JSONDecodeError, OSError):
            pass

    def _append_message(self, role: str, content: str) -> None:
        self.conversation_history.append(
            {
                "role": role,
                "content": content,
                "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
            }
        )

    def save_memories(self) -> None:
        self._append_message("system", "USER_SESSION_END")
        with open(self.memories_path, "w", encoding="utf-8") as f:
            json.dump(self.conversation_history, f, indent=2)

    def get_response(self, text: str) -> str:
        self._append_message("user", text)
        payload = {
            "model": self.model_name,
            "messages": self.conversation_history,
            "stream": False,
        }
        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=120,
            )
            response.raise_for_status()
        except requests.RequestException as e:
            self.conversation_history.pop()
            return f"Error generating response: {e}"

        assistant_message = response.json().get("message", {}).get("content", _NO_RESPONSE_MSG)
        self._append_message("assistant", assistant_message)
        return assistant_message
