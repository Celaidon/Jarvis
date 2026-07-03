from actions.apps import open_app
from actions.browser import google_search, chatgpt_search, youtube_search, spotify_search


def execute(intent: dict) -> str:
    action = intent.get("action")

    if action == "open_app":
        return open_app(intent.get("app", ""))
    elif action == "google_search":
        return google_search(intent.get("query", ""))
    elif action == "chatgpt_search":
        return chatgpt_search(intent.get("query", ""))
    elif action == "youtube_search":
        return youtube_search(intent.get("query", ""))
    elif action == "spotify_search":
        return spotify_search(intent.get("query", ""))
    elif action == "exit":
        return "exit"
    else:
        return "Sorry, I didn't understand that command."