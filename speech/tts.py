"""Text -> Speech using pyttsx3 (offline, no API key needed)."""
import pyttsx3

_engine = pyttsx3.init()
_engine.setProperty("rate", 175)


def speak(text: str) -> None:
    if not text:
        return
    _engine.say(text)
    _engine.runAndWait()