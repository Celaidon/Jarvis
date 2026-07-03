from ui.app import JarvisApp
from speech.whisper import listen_and_transcribe
from speech.tts import speak
from brain.grok import get_intent
from brain.planner import execute
from config import WAKE_WORD


def pipeline(app: JarvisApp):
    app.set_listening(True)
    text = listen_and_transcribe()
    app.set_listening(False)

    if not text:
        app.set_response("")
        return

    app.set_text(f'"{text}"')

    if WAKE_WORD not in text.lower():
        app.set_response("")
        return

    command = text.lower().split(WAKE_WORD, 1)[1].strip()
    if not command:
        speak("Yes?")
        app.set_response("Yes?")
        return

    intent = get_intent(command)
    result = execute(intent)

    if result == "exit":
        speak("Goodbye.")
        app.root.destroy()
        return

    print(result)
    speak(result)
    app.set_response(result)


if __name__ == "__main__":
    app = JarvisApp()
    app.run_pipeline(pipeline)
    app.run()