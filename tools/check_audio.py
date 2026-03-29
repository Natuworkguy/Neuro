from __future__ import annotations


def main() -> None:
    try:
        import pyaudio
    except Exception as e:
        print(f"PyAudio not available: {e}")
        return

    p = pyaudio.PyAudio()
    print("Available audio devices:")
    for i in range(p.get_device_count()):
        info = p.get_device_info_by_index(i)
        print(f"{i}: {info.get('name')} - Input channels: {info.get('maxInputChannels')}")
    p.terminate()


if __name__ == "__main__":
    main()
