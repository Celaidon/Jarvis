"""Microphone -> Text using sounddevice + faster-whisper (no PyAudio needed)."""
import numpy as np
import sounddevice as sd
import soundfile as sf
from faster_whisper import WhisperModel

_model = WhisperModel("small.en", device="cpu", compute_type="int8")

SAMPLE_RATE = 16000
SILENCE_THRESHOLD = 0.003
SILENCE_DURATION = 0.6  # seconds of silence to stop recording
MAX_DURATION = 10  # seconds, safety cap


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

    if len(chunks) < 3:  # require at least ~0.3s of actual audio
        return np.zeros((0,), dtype="float32")
    return np.concatenate(chunks).flatten()


def listen_and_transcribe() -> str:
    """Records from mic until silence, returns transcribed text."""
    audio = _record()
    if audio.size == 0:
        return ""

    # Skip near-silent clips entirely — avoids Whisper hallucinating text
    if np.abs(audio).max() < 0.006:
        return ""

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