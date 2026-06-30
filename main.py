from speech.whisper import listen_and_transcribe
from brain.grok import get_intent
from brain.planner import execute
from config import WAKE_WORD


def main():
    print("Jarvis is running. Say 'Jarvis' followed by a command.")
    while True:
        text = listen_and_transcribe()
        if not text:
            continue
        print(f"You said: {text}")

        if WAKE_WORD not in text.lower():
            continue

        command = text.lower().split(WAKE_WORD, 1)[1].strip()
        if not command:
            print("Yes?")
            continue

        intent = get_intent(command)
        result = execute(intent)
        print(result)


if __name__ == "__main__":
    main()
