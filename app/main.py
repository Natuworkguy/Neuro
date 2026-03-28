from __future__ import annotations

import multiprocessing
from typing import Any

from .chat import Chat, is_ollama_online
from .config_loader import load_config, write_default_config_if_missing
from .printer import PrinterManager
from .stt import STTError, record as stt_record
from .tts import TTSEngine
from .ui import NeuroWindow


class App:
    def __init__(self, config_path: str | None = None) -> None:
        write_default_config_if_missing(config_path)
        self.config: dict[str, Any] = load_config(config_path)
        self.running = True

        multiprocessing.freeze_support()

        self.tts = TTSEngine(
            rate=int(self.config["TTS_RATE"]),
            volume=float(self.config["TTS_VOLUME"]),
            voice_index=int(self.config["TTS_VOICE_INDEX"]),
            enabled=bool(self.config["TTS_ENABLED"]),
        )
        self.chat = Chat(
            base_url=str(self.config["OLLAMA_BASE_URL"]),
            model_name=str(self.config["OLLAMA_MODEL_NAME"]),
            memories_path=str(self.config["MEMORIES_PATH"]),
            system_prompt=self.config.get("SYSTEM_PROMPT"),
        )
        self.printers = PrinterManager(
            printer_configs=list(self.config.get("PRINTERS", [])),
            enabled=bool(self.config.get("PRINTER_ENABLED", True)),
        )

    def _voice_cycle(self, log=print) -> None:
        try:
            user_message = stt_record(
                device_index=self.config.get("STT_DEVICE_INDEX"),
                sample_rate=int(self.config.get("STT_SAMPLE_RATE", 16000)),
                silence_timeout=float(self.config.get("STT_SILENCE_TIMEOUT", 1.8)),
                model_path=str(self.config.get("STT_VOSK_MODEL_PATH")),
            )
        except STTError as e:
            log(f"STT error: {e}")
            return

        if not user_message:
            log("No speech detected.")
            return

        log(f"You: {user_message}")
        response = self.chat.get_response(user_message)
        if self.config.get("SHOW_RESPONSE", True):
            log(f"Neuro: {response}")
        self.tts.speak(response)

    def _ping_printers(self, log=print) -> None:
        results = self.printers.ping_all()
        if not results:
            log("No enabled printers configured.")
            return
        for r in results:
            status = "OK" if r.ok else "FAIL"
            log(f"[{status}] {r.printer_name}: {r.message}")

    def _send_gcode(self, command: str, log=print) -> None:
        cmd = command.strip()
        if not cmd:
            log("Cannot send empty G-code command.")
            return
        results = self.printers.send_gcode_all(cmd)
        if not results:
            log("No enabled printers configured.")
            return
        for r in results:
            status = "OK" if r.ok else "FAIL"
            log(f"[{status}] {r.printer_name}: {r.message}")

    def run_cli(self) -> None:
        print(f"=== {self.config.get('APP_NAME')} ===")
        online = is_ollama_online(str(self.config["OLLAMA_BASE_URL"]))
        print(f"Ollama online: {online}")

        try:
            while self.running:
                self._voice_cycle(print)
        except KeyboardInterrupt:
            print("Shutting down...")
        finally:
            self.chat.save_memories()

    def run_ui(self) -> None:
        win = NeuroWindow(
            app_name=str(self.config.get("APP_NAME", "Neuro")),
            on_voice_input=lambda: win.run_threaded(lambda: self._voice_cycle(win.post)),
            on_send_gcode=lambda cmd: win.run_threaded(lambda: self._send_gcode(cmd, win.post)),
            on_ping_printers=lambda: win.run_threaded(lambda: self._ping_printers(win.post)),
        )
        online = is_ollama_online(str(self.config["OLLAMA_BASE_URL"]))
        win.post(f"Ollama online: {online}")
        for voice in self.tts.list_voices()[:5]:
            win.post(f"Voice: {voice}")

        def on_close() -> None:
            self.chat.save_memories()
            win.root.destroy()

        win.root.protocol("WM_DELETE_WINDOW", on_close)
        win.run()

    def run(self) -> None:
        if str(self.config.get("UI_MODE", "tkinter")).lower() == "cli":
            self.run_cli()
        else:
            self.run_ui()
