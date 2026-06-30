import webbrowser
import urllib.parse


def _open(url: str) -> str:
    webbrowser.open(url)
    return f"Opened {url}"


def google_search(query: str) -> str:
    q = urllib.parse.quote(query)
    return _open(f"https://www.google.com/search?q={q}")


def chatgpt_search(query: str) -> str:
    q = urllib.parse.quote(query)
    return _open(f"https://chat.openai.com/?q={q}")


def youtube_search(query: str) -> str:
    q = urllib.parse.quote(query)
    return _open(f"https://www.youtube.com/results?search_query={q}")
