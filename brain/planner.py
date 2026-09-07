from actions.apps import open_app
from actions.browser import google_search, chatgpt_search, youtube_search, spotify_search
from actions.remote_desktop import (
    take_screenshot,
    mouse_click,
    type_text,
    press_key,
    adjust_volume,
    close_tab,
    close_window,
    close_app_name,
    media_control,
    system_control,
    open_chat,
)


def execute(intent: dict) -> dict | str:
    action = intent.get("action")

    if action == "open_chat":
        return open_chat(intent.get("target", ""))
    elif action == "open_app":
        return open_app(intent.get("app", ""))
    elif action == "close_app":
        return close_app_name(intent.get("app", ""))
    elif action == "close_tab":
        return close_tab()
    elif action == "close_window":
        return close_window()
    elif action == "google_search":
        return google_search(intent.get("query", ""))
    elif action == "chatgpt_search":
        return chatgpt_search(intent.get("query", ""))
    elif action == "youtube_search":
        return youtube_search(intent.get("query", ""))
    elif action == "spotify_search":
        return spotify_search(intent.get("query", ""))
    elif action == "screenshot":
        path = take_screenshot()
        return {"result": f"Screenshot taken and saved to {path}", "screenshot_path": path}
    elif action == "click":
        x = intent.get("x", 0)
        y = intent.get("y", 0)
        return mouse_click(x, y)
    elif action == "type_text":
        text = intent.get("text", "")
        return type_text(text)
    elif action == "press_key":
        key = intent.get("key", "")
        return press_key(key)
    elif action == "volume":
        val = intent.get("value", "up")
        return adjust_volume(val)
    elif action == "media":
        val = intent.get("value", "play")
        return media_control(val)
    elif action == "system":
        val = intent.get("value", "lock")
        return system_control(val)
    elif action == "exit":
        return "exit"
    elif action == "unknown":
        return intent.get("reply", "Sorry, I didn't understand that command.")
    else:
        return "Sorry, I didn't understand that command."
