"""Microphone -> Text using sounddevice + faster-whisper (no PyAudio needed)."""
import numpy as np
import sounddevice as sd
import soundfile as sf
import noisereduce as nr
from faster_whisper import WhisperModel

_model = WhisperModel("large-v3", device="cpu", compute_type="int8")

SAMPLE_RATE = 16000
SILENCE_THRESHOLD = 0.007
SILENCE_DURATION = 0.6
MAX_DURATION = 10


def _record() -> np.ndarray:
    print("Listening...")
    block_size = int(SAMPLE_RATE * 0.1)
    silence_blocks_needed = int(SILENCE_DURATION / 0.1)
    silent_count = 0
    started = False
    chunks = []

    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="float32") as stream:
        for _ in range(int(MAX_DURATION / 0.1)):
            block, _ = stream.read(block_size)
            volume = np.abs(block).mean()
            if volume > SILENCE_THRESHOLD:
                started = True
                silent_count = 0
                chunks.append(block.copy())
            elif started:
                silent_count += 1
                chunks.append(block.copy())
                if silent_count >= silence_blocks_needed:
                    break

    if len(chunks) < 3:
        return np.zeros((0,), dtype="float32")
    return np.concatenate(chunks).flatten()


def listen_and_transcribe() -> str:
    audio = _record()
    if audio.size == 0:
        return ""
    if np.abs(audio).max() < 0.015:
        return ""

    # Noise cancellation
    audio = nr.reduce_noise(y=audio, sr=SAMPLE_RATE)

    wav_path = "_temp.wav"
    sf.write(wav_path, audio, SAMPLE_RATE)

    segments, _ = _model.transcribe(wav_path, vad_filter=True)
    text = " ".join(seg.text for seg in segments).strip()
    return text


if __name__ == "__main__":
    while True:
        text = listen_and_transcribe()
        print("You said:")
        print(text)