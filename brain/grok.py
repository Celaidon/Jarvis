"""Send user command to Groq, get back structured JSON intent."""
import json
import re
from openai import OpenAI
from config import GROQ_API_KEY

_client = OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")

MODELS_TO_TRY = ["qwen/qwen3.6-27b", "openai/gpt-oss-20b", "groq/compound-mini"]

SYSTEM_PROMPT = """You are an intent extractor and desktop assistant planner.
Given a user command, respond with ONLY valid JSON (no markdown, no extra text) in one of these formats:

{"action": "open_app", "app": "<app name>"}
{"action": "google_search", "query": "<query>"}
{"action": "chatgpt_search", "query": "<query>"}
{"action": "youtube_search", "query": "<query>"}
{"action": "spotify_search", "query": "<query>"}
{"action": "screenshot"}
{"action": "click", "x": 100, "y": 200}
{"action": "type_text", "text": "<text to type>"}
{"action": "press_key", "key": "<key e.g. enter, space, volumeup, volumedown, volumemute>"}
{"action": "volume", "value": "up" | "down" | "mute"}
{"action": "exit"}
{"action": "unknown", "reply": "<short direct answer or text response>"}
"""


def _rule_fallback(user_command: str) -> dict | None:
    cmd = user_command.lower().strip()
    
    if cmd.startswith("open chat ") or cmd.startswith("select chat ") or cmd.startswith("chat "):
        target = re.sub(r"^(?:open|select)?\s*chat\s*", "", cmd).strip()
        return {"action": "open_chat", "target": target}
    elif cmd.startswith("open "):
        app_name = cmd[5:].strip()
        return {"action": "open_app", "app": app_name}
    elif cmd in ("close tab", "close current tab"):
        return {"action": "close_tab"}
    elif cmd in ("close window", "close current window", "close browser"):
        return {"action": "close_window"}
    elif cmd.startswith("close ") and not cmd.startswith("close tab") and not cmd.startswith("close window"):
        app_name = cmd[6:].strip()
        return {"action": "close_app", "app": app_name}
    elif "screenshot" in cmd:
        return {"action": "screenshot"}
    elif cmd.startswith("search google for "):
        return {"action": "google_search", "query": cmd[18:].strip()}
    elif cmd.startswith("search youtube for "):
        return {"action": "youtube_search", "query": cmd[19:].strip()}
    elif cmd.startswith("search spotify for "):
        return {"action": "spotify_search", "query": cmd[19:].strip()}
    elif "volume up" in cmd or "increase volume" in cmd:
        return {"action": "volume", "value": "up"}
    elif "volume down" in cmd or "decrease volume" in cmd:
        return {"action": "volume", "value": "down"}
    elif "mute" in cmd:
        return {"action": "volume", "value": "mute"}
    elif cmd in ("play", "pause", "play/pause"):
        return {"action": "media", "value": "play"}
    elif cmd in ("next song", "next track", "skip"):
        return {"action": "media", "value": "next"}
    elif cmd in ("prev song", "previous song", "previous track"):
        return {"action": "media", "value": "prev"}
    elif cmd in ("lock", "lock laptop", "lock screen"):
        return {"action": "system", "value": "lock"}
    elif cmd in ("show desktop", "desktop", "minimize all"):
        return {"action": "system", "value": "desktop"}
    elif cmd in ("sleep", "put to sleep"):
        return {"action": "system", "value": "sleep"}
    elif cmd in ("shutdown", "turn off"):
        return {"action": "system", "value": "shutdown"}
    elif cmd in ("cancel shutdown", "abort shutdown"):
        return {"action": "system", "value": "cancel shutdown"}
    elif cmd.startswith("type "):
        return {"action": "type_text", "text": cmd[5:].strip()}
    elif cmd.startswith("click "):
        coords = re.findall(r"\d+", cmd)
        if len(coords) >= 2:
            return {"action": "click", "x": int(coords[0]), "y": int(coords[1])}
    elif cmd in ("exit", "quit"):
        return {"action": "exit"}
    
    return None



def get_intent(user_command: str) -> dict:
    # 1. Fast rule check first for instant performance
    rule_intent = _rule_fallback(user_command)
    if rule_intent:
        return rule_intent

    # 2. LLM intent extraction fallback
    for model_name in MODELS_TO_TRY:
        try:
            response = _client.chat.completions.create(
                model=model_name,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_command},
                ],
            )
            raw = response.choices[0].message.content.strip()
            # Clean markdown JSON formatting if present
            raw = re.sub(r"^```(?:json)?", "", raw, flags=re.IGNORECASE).strip()
            raw = re.sub(r"```$", "", raw).strip()
            
            parsed = json.loads(raw)
            if isinstance(parsed, dict) and "action" in parsed:
                return parsed
        except Exception as e:
            print(f"[Groq LLM Warning] Model {model_name} failed: {e}")
            continue

    return {"action": "unknown", "reply": "Sorry, I couldn't understand that command."}
