"""Text -> Speech using pyttsx3 (offline, no API key needed)."""
from config import ENABLE_TTS

_engine = None


def _get_engine():
    global _engine
    if _engine is None:
        try:
            _engine = pyttsx3.init()
            _engine.setProperty("rate", 175)
        except Exception as e:
            print(f"[TTS Warning] Pyttsx3 init failed: {e}")
    return _engine


def speak(text: str) -> None:
    if not text or not ENABLE_TTS:
        return
    engine = _get_engine()
    if engine:
        try:
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"[TTS Error] {e}")