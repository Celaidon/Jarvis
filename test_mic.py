import sounddevice as sd
import numpy as np

with sd.InputStream(samplerate=16000, channels=1, dtype="float32") as s:
    for _ in range(100):
        b, _ = s.read(1600)
        print(f"{np.abs(b).mean():.4f}")