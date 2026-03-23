import json
import time
import pyaudio
import sys
import os
import pathlib

from vosk import Model, KaldiRecognizer
from colorama import Fore, Style
from typing import Optional

def record(DEVICE_INDEX: int, SAMPLE_RATE: int, SILENCE_TIMEOUT: float, model_path: Optional[str]) -> str:
    """
    Listens to the microphone until the user stops speaking,
    then returns the transcribed prompt as a string.
    """
    if model_path is None:
        print(f"{Fore.RED}ERROR: Vosk model path not supplied in config file (STT_VOSK_MODEL_PATH).{Style.RESET_ALL}")
        sys.exit(1)
    else:
        model_path = str(pathlib.Path(model_path).resolve())

        try:
            model = Model(model_path)
        except Exception as e:
            print(f"{Fore.RED}Error creating Vosk model: {str(e)}.")
            print("Ensure you have a Vosk model downloaded.")
            print(f"Refer to the documentation for more info.{Style.RESET_ALL}")
            sys.exit(1)

    recognizer = KaldiRecognizer(model, SAMPLE_RATE)

    mic = pyaudio.PyAudio()
    stream = mic.open(
        format=pyaudio.paInt16,
        channels=1,
        rate=SAMPLE_RATE,
        input=True,
        input_device_index=DEVICE_INDEX,
        frames_per_buffer=8192
    )
    stream.start_stream()

    print(f"{Fore.GREEN}Listening...{Style.RESET_ALL}")

    transcript_parts: list[str] = []
    last_speech_time: float = time.time()
    heard_something: bool = False

    try:
        while True:
            data = stream.read(4096, exception_on_overflow=False)

            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                text: str = result.get("text", "").strip()
                if text:
                    transcript_parts.append(text)
                    last_speech_time = time.time()
                    heard_something = True
                    print(f"  > {text}")
            else:
                partial = json.loads(recognizer.PartialResult())
                partial_text: str = partial.get("partial", "").strip()
                if partial_text:
                    last_speech_time = time.time()
                    heard_something = True
                    print(f"  ~ {partial_text}", end="\r")

            if heard_something and (time.time() - last_speech_time) > SILENCE_TIMEOUT:
                print()
                break

    finally:
        stream.stop_stream()
        stream.close()
        mic.terminate()

    final = json.loads(recognizer.FinalResult())
    final_text: str = final.get("text", "").strip()
    if final_text:
        transcript_parts.append(final_text)

    prompt = " ".join(transcript_parts).strip()
    return prompt
