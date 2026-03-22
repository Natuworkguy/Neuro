import requests
import os
import json

from typing import Optional
from colorama import Fore, Style

_DEFAULT_BASE_URL = "http://localhost:11434"
_NO_MODELS_MSG = "No Ollama models found on local server."
_NO_RESPONSE_MSG = "No response from Ollama."
_DEFAULT_SYSTEM_PROMPT = \
"""
You are a helpful AI assistant named Neuro. 
You are a voice assistant that can help with a variety of tasks.
You are friendly, helpful, and always try to provide accurate information.
As a voice assistant, the user will be speaking to you, and the user's input may contain typos or be less formal than written text.
You should do your best to understand the user's intent and provide a helpful response.
You were developed by @Natuworkguy.
"""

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
    def __init__(self, base_url: str, MEMORIES_PATH: Optional[str], SYSTEM_PROMPT: Optional[str] = None) -> None:
        self._MEMORIES_PATH = MEMORIES_PATH
        self.base_url = base_url.rstrip("/")
        if SYSTEM_PROMPT is not None:
            self.conversation_history = [{"role": "system", "content": SYSTEM_PROMPT}]
        else:
            self.conversation_history: list[dict[str, str]] = [{"role": "system", "content": _DEFAULT_SYSTEM_PROMPT}]
        if self._MEMORIES_PATH is None:
            self._MEMORIES_PATH = "memories.json"

        if os.path.exists(self._MEMORIES_PATH):
            with open(self._MEMORIES_PATH, 'r') as f:
                self.conversation_history = json.load(f)
        else:
            print(f"{Fore.YELLOW}Memories file not found. Continuing with no memory.{Style.RESET_ALL}")

    def _fetch_model_name(self) -> str | None:
        """Fetches the first available model name from the Ollama server."""
        response = requests.get(f"{self.base_url}/api/tags")
        response.raise_for_status()
        models = response.json().get("models", [])
        return models[0]["name"] if models else None

    def _append_message(self, role: str, content: str) -> None:
        """Appends a message to the conversation history."""
        self.conversation_history.append({"role": role, "content": content})

    def save_memories(self) -> None:
        if self._MEMORIES_PATH is None:
            return

        try:
            with open(self._MEMORIES_PATH, 'w') as f:
                json.dump(self.conversation_history, f, indent=4)
        except Exception as e:
            print(f"{Fore.YELLOW}ERROR: {e.__class__.__name__} when saving memories. \"{e}\"{Style.RESET_ALL}")
            print("Continuing without saving memories.")

    def get_response(self, text: str) -> str:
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

        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                headers={"Content-Type": "application/json"},
            )
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            self.conversation_history.pop()
            return f"Error generating response: {e}"

        assistant_message = (
            response.json()
            .get("message", {})
            .get("content", _NO_RESPONSE_MSG)
        )

        self._append_message("assistant", assistant_message)
        return assistant_message
