import requests
import os
import json
import pathlib
import sys
import datetime

from typing import Optional
from colorama import Fore, Style

_DEFAULT_BASE_URL = "http://localhost:11434"
_NO_MODELS_MSG = "No Ollama models found on local server."
_NO_RESPONSE_MSG = "No response from Ollama."

try: _DEFAULT_SYSTEM_PROMPT = \
    open(
        os.path.join(
            str(pathlib.Path(__file__).parent.parent),
            "resources",
            "DEFAULT_SYSTEM_PROMPT"
        ),
        'r'
    ).read()
except Exception as e:
    print(f"{Fore.RED}ERROR: Could not load default system prompt. (resources/DEFAULT_SYSTEM_PROMPT) \"{e}\"{Style.RESET_ALL}")
    sys.exit(1)

def is_ollama_online(host: str) -> bool:
    try:
        response = requests.get(f"{host}/", timeout=3)
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        return False
    except requests.exceptions.Timeout:
        return False

def fix_base_url(base_url: Optional[str], DO_LOGGING = False) -> str:
    if base_url is None:
        base_url = _DEFAULT_BASE_URL
        if DO_LOGGING:
            print(f"OLLAMA_BASE_URL not found in config file. Setting to default ({_DEFAULT_BASE_URL}).")

    return base_url

class Chat:
    def __init__(self, base_url: str, MODEL_NAME: Optional[str], MEMORIES_PATH: Optional[str], SYSTEM_PROMPT: Optional[str] = None) -> None:
        self._MEMORIES_PATH = MEMORIES_PATH
        self._MODEL_NAME = MODEL_NAME
        self.base_url = base_url.rstrip("/")

        self.conversation_history: list[dict[str, Optional[str]]]

        if self._MODEL_NAME is None:
            print(f"{Fore.RED}ERROR: Model name must be configured in config.toml.{Style.RESET_ALL}")
            sys.exit(1)

        if SYSTEM_PROMPT is not None:
            self.conversation_history = [{"role": "system", "content": SYSTEM_PROMPT}]
        else:
            self.conversation_history = [{"role": "system", "content": _DEFAULT_SYSTEM_PROMPT}]
        if self._MEMORIES_PATH is None:
            self._MEMORIES_PATH = "memories.json"

        if os.path.exists(self._MEMORIES_PATH):
            with open(self._MEMORIES_PATH, 'r') as f:
                self.conversation_history = json.load(f)
        else:
            print(f"{Fore.YELLOW}Memories file not found. Continuing with no memory.{Style.RESET_ALL}")

    def _fetch_model_name(self) -> str:
        if self._MODEL_NAME is None:
            return ''

        return self._MODEL_NAME

    def _append_message(self, role: str, content: str, DO_TIMESTAMP: bool = True) -> None:
        """Appends a message to the conversation history."""

        to_append: dict[str, Optional[str]] = {"role": role, "content": content}

        if DO_TIMESTAMP:
            now = datetime.datetime.now()
            now_str = now.strftime("%Y-%m-%d %H:%M:%S")
            to_append.update({"timestamp": now_str})

        self.conversation_history.append(to_append)

    def save_memories(self) -> None:
        if self._MEMORIES_PATH is None:
            return

        self._append_message("system", "USER_SESSION_END")

        try:
            with open(self._MEMORIES_PATH, 'w') as f:
                json.dump(self.conversation_history, f, indent=4)
        except Exception as e:
            print(f"{Fore.YELLOW}ERROR: {e.__class__.__name__} when saving memories. \"{e}\"{Style.RESET_ALL}")
            print("Continuing without saving memories.")

    def get_response(self, text: str, do_error_print: bool) -> str:
        """
        Sends a prompt to Ollama with conversation memory, auto-detects the
        first available model, and returns the assistant's response.

        Args:
            text: The user's input message.

        Returns:
            The assistant's response string, or an error message on failure.
        """
        try:
            model_name = self._fetch_model_name()
        except requests.exceptions.RequestException as e:
            return f"Error fetching models: {e}"

        if model_name is None:
            return _NO_MODELS_MSG

        self._append_message("user", text)

        payload = {
            "model": model_name,
            "messages": self.conversation_history,
            "stream": False,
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
            self.conversation_history.pop()

            error = f"Error generating response: {e}"

            if do_error_print:
                print(error)

            return error

        assistant_message = (
            response.json()
            .get("message", {})
            .get("content", _NO_RESPONSE_MSG)
        )

        self._append_message("assistant", assistant_message)
        return assistant_message
