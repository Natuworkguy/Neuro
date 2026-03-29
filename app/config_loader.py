from __future__ import annotations

import os
import pathlib
try:
    import tomllib  # py3.11+
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib
from typing import Any

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent

DEFAULT_CONFIG: dict[str, Any] = {
    "APP_NAME": "Neuro Local Assistant",
    "SHOW_RESPONSE": True,
    "OLLAMA_BASE_URL": "http://127.0.0.1:11434",
    "OLLAMA_MODEL_NAME": "llama3.1:8b",
    "SYSTEM_PROMPT": "You are Neuro, a practical offline voice assistant.",
    "MEMORIES_PATH": "memories.json",
    "UI_MODE": "tkinter",  # tkinter|cli
    "WINDOWS_OPTIMIZED": True,
    "STT_DEVICE_INDEX": None,
    "STT_SAMPLE_RATE": 16000,
    "STT_SILENCE_TIMEOUT": 1.8,
    "STT_VOSK_MODEL_PATH": "models/vosk-model-small-en-us-0.15",
    "TTS_ENABLED": True,
    "TTS_RATE": 175,
    "TTS_VOLUME": 1.0,
    "TTS_VOICE_INDEX": 0,
    "PRINTER_ENABLED": True,
    "PRINTERS": [
        {
            "name": "local_com_printer",
            "type": "serial",
            "port": "COM3",
            "baudrate": 115200,
            "timeout": 2.0,
            "enabled": False,
        },
        {
            "name": "lan_printer",
            "type": "network",
            "host": "192.168.1.50",
            "port": 9100,
            "timeout": 2.0,
            "enabled": False,
        },
    ],
}


def get_config_path(path: str | None = None) -> pathlib.Path:
    if path:
        return pathlib.Path(path)
    return PROJECT_ROOT / "config.toml"


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_config(path: str | None = None) -> dict[str, Any]:
    config_path = get_config_path(path)
    if not config_path.exists():
        return dict(DEFAULT_CONFIG)

    with open(config_path, "rb") as f:
        parsed = tomllib.load(f)

    merged = _deep_merge(DEFAULT_CONFIG, parsed)

    # Normalize path-like values
    memories_path = pathlib.Path(str(merged["MEMORIES_PATH"]))
    if not memories_path.is_absolute():
        merged["MEMORIES_PATH"] = str(PROJECT_ROOT / memories_path)

    vosk_path = pathlib.Path(str(merged["STT_VOSK_MODEL_PATH"]))
    if not vosk_path.is_absolute():
        merged["STT_VOSK_MODEL_PATH"] = str(PROJECT_ROOT / vosk_path)

    return merged


def write_default_config_if_missing(path: str | None = None) -> pathlib.Path:
    config_path = get_config_path(path)
    if config_path.exists():
        return config_path

    config_path.write_text(
        """# Neuro Voice Assistant config
APP_NAME = "Neuro Local Assistant"
SHOW_RESPONSE = true
OLLAMA_BASE_URL = "http://127.0.0.1:11434"
OLLAMA_MODEL_NAME = "llama3.1:8b"
SYSTEM_PROMPT = "You are Neuro, a practical offline voice assistant."
MEMORIES_PATH = "memories.json"
UI_MODE = "tkinter"
WINDOWS_OPTIMIZED = true

STT_DEVICE_INDEX = 0
STT_SAMPLE_RATE = 16000
STT_SILENCE_TIMEOUT = 1.8
STT_VOSK_MODEL_PATH = "models/vosk-model-small-en-us-0.15"

TTS_ENABLED = true
TTS_RATE = 175
TTS_VOLUME = 1.0
TTS_VOICE_INDEX = 0

PRINTER_ENABLED = true

[[PRINTERS]]
name = "local_com_printer"
type = "serial"
port = "COM3"
baudrate = 115200
timeout = 2.0
enabled = false

[[PRINTERS]]
name = "lan_printer"
type = "network"
host = "192.168.1.50"
port = 9100
timeout = 2.0
enabled = false
""",
        encoding="utf-8",
    )
    return config_path


def is_windows() -> bool:
    return os.name == "nt"
