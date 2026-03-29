<div align="center">

# 🧠 Neuro Voice Assistant
### *Fully Local • Windows-First • 3D-Printer Aware*

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Local-First](https://img.shields.io/badge/AI-Local%20First-success)
![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-informational)
![UI](https://img.shields.io/badge/UI-Tkinter-8A2BE2)

</div>

Neuro is a **fully local voice assistant** designed to work best on **Windows** while staying as cross-platform as possible.

It combines:
- 🎙️ **Vosk** for offline speech-to-text
- 🧠 **Ollama** for local LLM inference
- 🔊 **pyttsx3** for local text-to-speech
- 🖨️ **Serial (COM) + Network printer support** for 3D printer control
- 🖥️ **Tkinter desktop UI** for one-click voice and printer actions

---

## ✨ Highlights

- **Offline-first pipeline** (voice in, LLM response, voice out)
- **Windows-friendly defaults** (COM serial pattern, desktop UI)
- **Config-driven 3D printer connections**
- **Memory persistence** (`memories.json`)
- **Simple, clean dark-style UI** with quick action buttons

---

## 🚀 Quick Start

### 1) Install dependencies

```bash
pip install -r requirements.txt
```

### 2) Install and start Ollama

```bash
ollama serve
ollama pull llama3.1:8b
```

### 3) Download a Vosk model

Download from <https://alphacephei.com/vosk/models> and extract to:

```text
models/vosk-model-small-en-us-0.15/
```

### 4) Launch Neuro

```bash
python run.py
```

> On first run, Neuro auto-creates `config.toml` if it doesn't exist.

---

## ⚙️ Configuration (`config.toml`)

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

### 🖨️ 3D Printer Modes

| Mode | Best For | Required Keys |
|---|---|---|
| `serial` | USB/COM direct connection (great on Windows) | `port`, `baudrate`, `timeout` |
| `network` | LAN-connected printer servers | `host`, `port`, `timeout` |

**Tip:** set `enabled = true` only for printers you want Neuro to talk to.

---

## 🧭 Usage

In the desktop UI:
- **🎙 Listen** → captures speech and sends prompt to Ollama
- **🔌 Ping Printers** → checks enabled printer connectivity
- **📤 Send G-code** → sends one G-code line (e.g., `M105`)

For CLI mode, set:

```toml
UI_MODE = "cli"
```

---

## 🧪 Testing

```bash
pytest
```

The test suite validates key offline logic, including:
- config defaults + bootstrap behavior
- printer filtering and unsupported-type handling

---

## 🛠️ Troubleshooting

- **Ollama offline** → ensure `ollama serve` is running and `OLLAMA_BASE_URL` is correct.
- **No STT output** → verify Vosk model path and microphone device index.
- **Need input device index** → run:
  ```bash
  python tools/check_audio.py
  ```
- **Printer communication fails** → validate COM/IP settings, baudrate, cable/network path, and firmware expectations.

---

## 📌 Notes

- Neuro is designed for **local-first workflows** with minimal cloud dependence.
- Hardware-dependent features (microphones, speakers, printers) rely on your machine/runtime setup.
