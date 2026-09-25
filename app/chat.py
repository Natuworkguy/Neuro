import requests
import os
import json
import pathlib
import sys
import datetime

from typing import Optional
from colorama import Fore, Style

from .tools import TOOL_DEFINITIONS, execute_tool

_DEFAULT_BASE_URL = "http://localhost:11434"
_NO_MODELS_MSG = "No Ollama models found on local server."
_NO_RESPONSE_MSG = "No response from Ollama."
_MAX_TOOL_ROUNDS = 6

try:
    _DEFAULT_SYSTEM_PROMPT = open(
        os.path.join(
            str(pathlib.Path(__file__).parent.parent),
            "resources",
            "DEFAULT_SYSTEM_PROMPT",
        ),
        "r",
    ).read()
except Exception as e:
    print(f"{Fore.RED}ERROR: Could not load default system prompt. \"{e}\"{Style.RESET_ALL}")
    sys.exit(1)


def is_ollama_online(host: str) -> bool:
    try:
        response = requests.get(f"{host}/", timeout=3)
        return response.status_code == 200
    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
        return False


def fix_base_url(base_url: Optional[str], DO_LOGGING: bool = False) -> str:
    if base_url is None:
        base_url = _DEFAULT_BASE_URL
        if DO_LOGGING:
            print(f"OLLAMA_BASE_URL not found in config. Using default ({_DEFAULT_BASE_URL}).")
    return base_url


class Chat:
    def __init__(self, base_url: str, MODEL_NAME: Optional[str], MEMORIES_PATH: Optional[str]) -> None:
        self._MEMORIES_PATH = MEMORIES_PATH
        self._MODEL_NAME = MODEL_NAME
        self.base_url = base_url.rstrip("/")

        if self._MODEL_NAME is None:
            print(f"{Fore.RED}ERROR: Model name must be configured in config.toml.{Style.RESET_ALL}")
            sys.exit(1)

        self.conversation_history: list[dict] = [{"role": "system", "content": _DEFAULT_SYSTEM_PROMPT}]

        if self._MEMORIES_PATH is None:
            self._MEMORIES_PATH = "memories.json"

        if os.path.exists(self._MEMORIES_PATH):
            with open(self._MEMORIES_PATH, "r") as f:
                self.conversation_history = json.load(f)
        else:
            print(f"{Fore.YELLOW}Memories file not found. Starting fresh.{Style.RESET_ALL}")

    def _fetch_model_name(self) -> str:
        return self._MODEL_NAME or ""

    def _append_message(self, role: str, content: str, DO_TIMESTAMP: bool = True) -> None:
        entry: dict = {"role": role, "content": content}
        if DO_TIMESTAMP:
            entry["timestamp"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.conversation_history.append(entry)

    def save_memories(self) -> None:
        if self._MEMORIES_PATH is None:
            return

        self._append_message("system", "USER_SESSION_END")

        try:
            with open(self._MEMORIES_PATH, "w") as f:
                json.dump(self.conversation_history, f, indent=4)
        except Exception as e:
            print(f"{Fore.YELLOW}ERROR saving memories: {e}{Style.RESET_ALL}")

    def get_response(self, text: str, do_error_print: bool) -> str:
        """Send user message to Ollama, execute any tool calls, and return the final reply."""
        model_name = self._fetch_model_name()
        self._append_message("user", text)

        for round_num in range(_MAX_TOOL_ROUNDS):
            payload = {
                "model": model_name,
                "messages": self.conversation_history,
                "stream": False,
                "tools": TOOL_DEFINITIONS,
            }

            print(f"{Fore.BLUE}Generating response...{Style.RESET_ALL}")
            try:
                response = requests.post(
                    f"{self.base_url}/api/chat",
                    json=payload,
                    headers={"Content-Type": "application/json"},
                )
                response.raise_for_status()
            except requests.exceptions.RequestException as e:
                # Roll back the user message on first-round failure
                if round_num == 0:
                    self.conversation_history.pop()
                error = f"Error generating response: {e}"
                if do_error_print:
                    print(error)
                return error

            message = response.json().get("message", {})
            tool_calls = message.get("tool_calls") or []

            if not tool_calls:
                # No tools requested — this is the final answer.
                reply = message.get("content", _NO_RESPONSE_MSG)
                self._append_message("assistant", reply)
                return reply

            # Model wants to call tools: record the assistant turn, then run each tool.
            self.conversation_history.append({
                "role": "assistant",
                "content": message.get("content", "") or "",
                "tool_calls": tool_calls,
            })

            for call in tool_calls:
                fn = call.get("function", {})
                tool_name = fn.get("name", "")
                tool_args = fn.get("arguments", {})
                tool_id = call.get("id", "")

                result = execute_tool(tool_name, tool_args)

                self.conversation_history.append({
                    "role": "tool",
                    "content": result,
                    "tool_call_id": tool_id,
                })

        # Reached max rounds without a plain-text reply.
        fallback = "I've finished the requested actions."
        self._append_message("assistant", fallback)
        return fallback
