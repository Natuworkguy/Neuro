import pyttsx3
import multiprocessing


def _speak_worker(text: str, rate: int, volume: float, voice_index: int) -> None:
    """Runs in a separate process — fresh engine every time, no state issues."""
    engine = pyttsx3.init()
    engine.setProperty("rate", rate)
    engine.setProperty("volume", volume)

    voices = engine.getProperty("voices")
    if voices and voice_index < len(voices): # pyright: ignore[reportArgumentType]
        engine.setProperty("voice", voices[voice_index].id) # pyright: ignore[reportIndexIssue]

    engine.say(text)
    engine.runAndWait()
    engine.stop()


class TTSEngine:
    """
    Reliable TTS engine that spawns a fresh process per utterance.
    Avoids all pyttsx3 runAndWait() state corruption issues.
    """

    def __init__(self, rate: int = 175, volume: float = 1.0, voice_index: int = 0) -> None:
        self._rate = rate
        self._volume = volume
        self._voice_index = voice_index

    def speak(self, text: str, block: bool = True) -> multiprocessing.Process:
        """
        Speak the given text.
        - block=True  → waits until speech is finished before returning
        - block=False → returns immediately (fire and forget)
        """
        p = multiprocessing.Process(
            target=_speak_worker,
            args=(text, self._rate, self._volume, self._voice_index),
            daemon=True
        )
        p.start()
        if block:
            p.join()
        return p

    def list_voices(self) -> None:
        """Print available system voices."""
        engine = pyttsx3.init()
        for i, voice in enumerate(engine.getProperty("voices")): # type: ignore
            print(f"[{i}] {voice.name} | {voice.id}")
        engine.stop()
