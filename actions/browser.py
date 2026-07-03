import webbrowser
import urllib.parse


def _open(url: str) -> str:
    webbrowser.open(url)
    return f"Opened {url}"


def google_search(query: str) -> str:
    return _open(f"https://www.google.com/search?q={urllib.parse.quote(query)}")


def chatgpt_search(query: str) -> str:
    return _open(f"https://chat.openai.com/?q={urllib.parse.quote(query)}")


def youtube_search(query: str) -> str:
    return _open(f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}")


def spotify_search(query: str) -> str:
    return _open(f"https://open.spotify.com/search/{urllib.parse.quote(query)}")