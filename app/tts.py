from __future__ import annotations

import multiprocessing


class TTSEngine:
    def __init__(self, rate: int = 175, volume: float = 1.0, voice_index: int = 0, enabled: bool = True) -> None:
        self._rate = rate
        self._volume = volume
        self._voice_index = voice_index
        self._enabled = enabled

    @staticmethod
    def _speak_worker(text: str, rate: int, volume: float, voice_index: int) -> None:
        import pyttsx3

        engine = pyttsx3.init()
        engine.setProperty("rate", rate)
        engine.setProperty("volume", volume)
        voices = engine.getProperty("voices")
        if voices and 0 <= voice_index < len(voices):
            engine.setProperty("voice", voices[voice_index].id)
        engine.say(text)
        engine.runAndWait()
        engine.stop()

    def speak(self, text: str, block: bool = True) -> multiprocessing.Process | None:
        if not self._enabled:
            return None
        p = multiprocessing.Process(
            target=self._speak_worker,
            args=(text, self._rate, self._volume, self._voice_index),
            daemon=True,
        )
        p.start()
        if block:
            p.join()
        return p

    def list_voices(self) -> list[str]:
        try:
            import pyttsx3
        except Exception:
            return []
        engine = pyttsx3.init()
        voice_names: list[str] = []
        for i, voice in enumerate(engine.getProperty("voices")):
            voice_names.append(f"[{i}] {voice.name} | {voice.id}")
        engine.stop()
        return voice_names
