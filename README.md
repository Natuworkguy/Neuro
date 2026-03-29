# Neuro Voice Assistant

A Python-based voice-enabled chatbot that combines speech recognition, text-to-speech, and AI conversation capabilities using Ollama as the LLM backend.

## Features

- **Speech-to-Text (STT)**: Real-time voice input using Vosk with silence detection
- **Text-to-Speech (TTS)**: Natural voice output with configurable voice selection
- **AI Chat**: LLM-powered conversations via Ollama integration
- **Conversation Memory**: Persistent conversation history stored as JSON
- **Configurable Settings**: Easy configuration via `config.toml`
- **Cross-platform Audio**: PyAudio support for multiple audio devices

## Requirements

- Python 3.8+
- Ollama server running locally or on a network
- Microphone and speakers (or audio I/O devices)

### Python Dependencies

- `colorama` - Colored terminal output
- `pyttsx3` - Text-to-speech engine
- `vosk` - Speech-to-text recognition
- `pyaudio` - Audio I/O

## Installation

1. **Clone the repository** (or navigate to the project directory)

2. **Create a virtual environment** (optional but recommended):

   ```bash
   python -m venv env
   .\env\Scripts\activate  # On Windows
   # or
   source env/bin/activate  # On macOS/Linux
   ```

3. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

4. **Download Vosk model**:
   - The project expects a Vosk model in `models/vosk-model-small-en-us-0.15/`
   - Download from: [https://alphacephei.com/vosk/models](https://alphacephei.com/vosk/models)
   - Extract to the `models/` directory

5. **Set up Ollama**:
   - Install Ollama from [https://ollama.ai](https://ollama.ai)
   - Start the Ollama server
   - Pull a language model: `ollama pull mistral` (or your preferred model)

## Configuration

Edit `config.toml` to customize settings.
These are the default settings:

```toml
OLLAMA_BASE_URL = "http://192.168.12.34:11434" # Ollama server URL
OLLAMA_MODEL_NAME = "gemma2"                   # Model name to use
MEMORIES_PATH = "memories.json"                # Conversation history file
SYSTEM_PROMPT = "You are a helpful assistant." # Ollama model system prompt
SHOW_RESPONSE = true                           # Enable showing the model's response in the console in addition to speaking it.
STT_DEVICE_INDEX = 3                           # Audio input device
STT_VOSK_MODEL_PATH = "models/vosk-model-small-en-us-0.15"
STT_SILENCE_TIMEOUT = 2.0                      # Seconds of silence to end recording
TTS_VOLUME = 1.0                               # Volume (0.0-1.0)
TTS_RATE = 175                                 # Speech rate (words per minute)
```

### Finding Your Audio Device Index

If Neuro cannot hear you, try changing the input device.
To do this, change the STT_DEVICE_INDEX on config.toml.
To find the correct audio device index for your microphone, run:

```bash
python3 tools/check_audio.py
```

This command outputs a list with the following format:

```text
[INDEX]: [NAME] - Input channels: [INPUT CHANNELS]
```

Find the input device that you want to use, then put the index into config.toml.

## Usage

Run the voice assistant:

```bash
python run.py
```

The assistant will:

1. Start and verify the Ollama server connection
2. List available system voices (you can customize which voice is used)
3. Begin listening for voice input
4. Process your speech, get a response from Ollama's LLM
5. Speak the response back to you
6. Repeat until you press `Ctrl+C`

When you exit (Ctrl+C), it automatically saves the conversation history to `memories.json` (or whatever file is configured in config.toml).

## Project Structure

```text
.
├── run.py                    # Main entry point
├── config.toml              # Configuration file
├── requirements.txt         # Python dependencies
├── memories.json           # Conversation history (auto-created)
├── app/
│   ├── __init__.py         # Main App class
│   ├── chat.py             # Chat/LLM interface with Ollama
│   ├── config_loader.py    # Configuration loading
│   ├── stt.py              # Speech-to-text with Vosk
│   └── tts.py              # Text-to-speech with pyttsx3
├── models/
│   └── vosk-model-small-en-us-0.15/  # Vosk model directory
└── env/                    # Virtual environment (if created)
```

## How It Works

1. **Audio Input**: The `stt.py` module listens to your configured microphone using PyAudio
2. **Speech Recognition**: Vosk processes the audio and converts it to text
3. **Chat Processing**: The `chat.py` module sends your message to the Ollama LLM server
4. **Memory Management**: Your conversation is tracked in memory for context
5. **Audio Output**: pyttsx3 converts the LLM response to speech and plays it

## Troubleshooting

### Ollama Server Not Found

- Ensure Ollama is running: `ollama serve`
- Check the `OLLAMA_BASE_URL` in config.toml matches your server address
- Test connectivity: `curl http://your-ollama-url/`

### No Audio Input / Output

- Verify `STT_DEVICE_INDEX` is correct using the audio device script above
- Check microphone/speaker are properly connected
- Run `python run.py` and look for audio device errors

### Vosk Model Not Found

- Ensure the model path in config.toml is correct
- Download the model from: [https://alphacephei.com/vosk/models](https://alphacephei.com/vosk/models)

## License

Created by @Natuworkguy

## Contributing

Feel free to submit issues and enhancement requests!

---

**Note**: This assistant requires an active Ollama server to function. It works best with models optimized for conversation like Mistral, Llama 2, or similar.
