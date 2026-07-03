"""Send user command to Groq, get back structured JSON intent."""
import json
from openai import OpenAI
from config import GROQ_API_KEY

_client = OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")

SYSTEM_PROMPT = """You are an intent extractor for a desktop assistant.
Given a user command, respond with ONLY valid JSON (no markdown, no extra text)
in one of these formats:

{"action": "open_app", "app": "<app name>"}
{"action": "google_search", "query": "<query>"}
{"action": "chatgpt_search", "query": "<query>"}
{"action": "youtube_search", "query": "<query>"}
{"action": "spotify_search", "query": "<query>"}
{"action": "unknown"}{"action": "exit"}
"""


def get_intent(user_command: str) -> dict:
    response = _client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_command},
        ],
    )
    raw = response.choices[0].message.content.strip().strip("`").replace("json\n", "", 1)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"action": "unknown"}