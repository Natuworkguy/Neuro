# Neuro Voice Assistant (Local + 3D Printer Control)

Neuro is a **fully-local** voice assistant focused on **Windows-first reliability** while remaining cross-platform (Windows/macOS/Linux).

It uses:
- **Vosk** for offline STT
- **Ollama** for local LLM inference
- **pyttsx3** for local TTS
- **pyserial / sockets** for 3D printer communication via COM (serial) or LAN
- **Tkinter UI** for a lightweight desktop interface

## Key Features

- Offline speech recognition and speech output
- Ollama chat with persisted memory (`memories.json`)
- "Cool" dark-themed Tkinter control panel
- Multi-printer support from `config.toml`
  - Serial printers (e.g., `COM3` on Windows)
  - Network printers (`host` + `port`)
- Send/ping G-code to enabled printers directly from the UI

---

## Quick Start

### 1) Install dependencies

```bash
pip install -r requirements.txt
```

### 2) Install and run Ollama

```bash
ollama serve
ollama pull llama3.1:8b
```

### 3) Download a Vosk model

Download from <https://alphacephei.com/vosk/models> and extract to:

```text
models/vosk-model-small-en-us-0.15/
```

### 4) Run the app

```bash
python run.py
```

On first run, `config.toml` is auto-created if missing.

---

## Configuration (`config.toml`)

```toml
APP_NAME = "Neuro Local Assistant"
SHOW_RESPONSE = true
OLLAMA_BASE_URL = "http://127.0.0.1:11434"
OLLAMA_MODEL_NAME = "llama3.1:8b"
SYSTEM_PROMPT = "You are Neuro, a practical offline voice assistant."
MEMORIES_PATH = "memories.json"
UI_MODE = "tkinter" # or "cli"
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
```

### 3D Printer Notes

- Enable only the printers you want (`enabled = true`).
- Serial mode uses pyserial and is ideal for direct Windows COM cable workflows.
- Network mode opens a TCP connection and sends raw G-code lines.

---

## Usage

- Press **🎙 Listen** to capture speech and send to Ollama.
- Press **🔌 Ping Printers** to test enabled printer connections.
- Enter G-code (e.g., `M105`) and press **📤 Send G-code**.

---

## Testing

Run:

```bash
pytest
```

These tests validate config defaults/merging and printer logic behavior in offline environments.

---

## Troubleshooting

- **Ollama offline**: verify `ollama serve` and URL in config.
- **No STT**: verify Vosk model path and microphone device index.
- **No audio devices listed**: run `python tools/check_audio.py`.
- **Printer comms fail**: verify COM port permissions, cable, baudrate, IP/port, and printer firmware expectations.

