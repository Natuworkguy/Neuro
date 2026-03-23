import sys
import colorama

from colorama import Fore, Style

from .config_loader import load_config
from .chat import Chat, fix_base_url, is_ollama_online
from .tts import multiprocessing, TTSEngine
from .stt import record as stt_record

colorama.init(autoreset=False)

config = load_config()

class App:
    def __init__(self) -> None:
        print("=== Neuro Voice Assistant - Made by @Natuworkguy ===\n\n")
        self.running = True
        self._OLLAMA_BASE_URL = fix_base_url(config.get("OLLAMA_BASE_URL", None), DO_LOGGING=True)
        multiprocessing.freeze_support()
        self.tts = TTSEngine(rate=config.get("TTS_RATE", 175), volume=config.get("TTS_VOLUME", 1.0), voice_index=0)

        print("=== Available Voices ===")
        self.tts.list_voices()
        print("=== End of Voice List ===")
        print("Used Voice 0\n")

        self.chat = Chat(base_url=self._OLLAMA_BASE_URL, MODEL_NAME=config.get("OLLAMA_MODEL_NAME", None) ,MEMORIES_PATH=config.get("MEMORIES_PATH", None), SYSTEM_PROMPT=config.get("SYSTEM_PROMPT", None))
        print(f"Configured chat to Ollama server at {self._OLLAMA_BASE_URL}")
        print("Testing ollama server...")
        if not is_ollama_online(self._OLLAMA_BASE_URL):
            print(f"{Fore.RED}ERROR: Ollama server is not online{Style.RESET_ALL}")
            sys.exit(1)
        else:
            print("Ollama server is online")

    def cycle(self) -> None:
        user_message = stt_record(DEVICE_INDEX=config.get("STT_DEVICE_INDEX", 3), SAMPLE_RATE=config.get("STT_SAMPLE_RATE", 44100), SILENCE_TIMEOUT=config.get("STT_SICENCE_TIMEOUT", 2.0), model_path=config.get("STT_VOSK_MODEL_PATH", None))
        show_response = config.get("SHOW_RESPONSE", False)

        response = self.chat.get_response(user_message, not show_response)
        if show_response:
            print('\n' + response)
        self.tts.speak(response)

    def run(self) -> None:
        print("Starting app...")
        try:
            while self.running:
               self.cycle()
        except KeyboardInterrupt:
            print(f"{Fore.YELLOW}Received KeyboardInterrupt.{Style.RESET_ALL}")
            print("Stopping cycle loop...")
            self.running = False

            print("\n=== Running cleanup tasks ===")
            self.tasks = [{'SAVE_MEMORIES': self.chat.save_memories}]
            for task in self.tasks:
                for task_name, task_func in task.items():
                    print(f"Saving agent memories... (Task {task_name})")
                    task_func()
                    print(f"{Fore.GREEN}Task {task_name} completed.{Style.RESET_ALL}")
            print("All tasks completed.\n")

            print("Exiting...")

        sys.exit()
