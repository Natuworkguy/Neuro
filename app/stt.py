from __future__ import annotations

import json
import pathlib
import time
from typing import Optional


class STTError(RuntimeError):
    pass


def record(device_index: Optional[int], sample_rate: int, silence_timeout: float, model_path: str) -> str:
    try:
        import pyaudio
        from vosk import KaldiRecognizer, Model
    except Exception as e:  # pragma: no cover - dependency/env specific
        raise STTError(f"STT dependencies unavailable: {e}") from e

    path = pathlib.Path(model_path).resolve()
    if not path.exists():
        raise STTError(f"Vosk model path does not exist: {path}")

    try:
        model = Model(str(path))
    except Exception as e:
        raise STTError(f"Failed to load Vosk model: {e}") from e

    recognizer = KaldiRecognizer(model, sample_rate)

    mic = pyaudio.PyAudio()
    stream = mic.open(
        format=pyaudio.paInt16,
        channels=1,
        rate=sample_rate,
        input=True,
        input_device_index=device_index,
        frames_per_buffer=8192,
    )

    stream.start_stream()
    transcript_parts: list[str] = []
    last_speech_time = time.time()
    heard_something = False

    try:
        while True:
            data = stream.read(4096, exception_on_overflow=False)
            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                text = result.get("text", "").strip()
                if text:
                    transcript_parts.append(text)
                    heard_something = True
                    last_speech_time = time.time()
            else:
                partial = json.loads(recognizer.PartialResult())
                if partial.get("partial", "").strip():
                    heard_something = True
                    last_speech_time = time.time()

            if heard_something and (time.time() - last_speech_time) > silence_timeout:
                break
    finally:
        stream.stop_stream()
        stream.close()
        mic.terminate()

    final = json.loads(recognizer.FinalResult())
    final_text = final.get("text", "").strip()
    if final_text:
        transcript_parts.append(final_text)

    return " ".join(transcript_parts).strip()
