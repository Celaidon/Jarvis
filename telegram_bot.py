"""Jarvis Telegram Bot — Control your laptop from anywhere via Telegram."""
import os
import sys
import time
import json
import tempfile
import urllib.request
import urllib.parse
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_ALLOWED_CHAT_ID
from brain.grok import get_intent
from brain.planner import execute
from actions.remote_desktop import take_screenshot

BASE_URL = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"


def _make_request(method: str, params: dict = None, data: bytes = None, headers: dict = None) -> dict:
    url = f"{BASE_URL}/{method}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    
    req = urllib.request.Request(url, data=data, headers=headers or {})
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"[Telegram Request Error] {method}: {e}")
        return {"ok": False, "error": str(e)}


def send_message(chat_id: int | str, text: str):
    return _make_request("sendMessage", params={"chat_id": chat_id, "text": text})


def send_photo(chat_id: int | str, photo_path: str, caption: str = ""):
    boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
    body = []
    
    # Add chat_id
    body.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{chat_id}\r\n".encode())
    if caption:
        body.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n".encode())
    
    # Add photo file
    filename = os.path.basename(photo_path)
    body.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"{filename}\"\r\nContent-Type: image/png\r\n\r\n".encode())
    with open(photo_path, "rb") as f:
        body.append(f.read())
    body.append(f"\r\n--{boundary}--\r\n".encode())
    
    payload = b"".join(body)
    headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
    return _make_request("sendPhoto", data=payload, headers=headers)


def get_file_path(file_id: str) -> str | None:
    res = _make_request("getFile", params={"file_id": file_id})
    if res.get("ok"):
        return res["result"]["file_path"]
    return None


def download_file(file_path: str) -> str | None:
    url = f"https://api.telegram.org/file/bot{TELEGRAM_BOT_TOKEN}/{file_path}"
    temp_dir = tempfile.gettempdir()
    local_path = os.path.join(temp_dir, os.path.basename(file_path))
    try:
        urllib.request.urlretrieve(url, local_path)
        return local_path
    except Exception as e:
        print(f"[Download Error] {e}")
        return None


def process_command(text: str) -> tuple[str, str | None]:
    """Processes natural language or text command. Returns (response_text, screenshot_path)."""
    text_clean = text.strip()
    
    # Direct command shortcuts
    if text_clean in ("/start", "/help"):
        help_msg = (
            "🤖 *Jarvis Laptop Controller*\n\n"
            "You can send text or voice notes to control your laptop:\n"
            "• *Take Screenshot*: Send `/screenshot` or 'take screenshot'\n"
            "• *Open Apps*: 'open Brave', 'open VS Code', 'open notepad'\n"
            "• *Web Search*: 'search google for ...', 'search youtube for ...'\n"
            "• *Volume*: 'volume up', 'volume down', 'mute'\n"
            "• *Mouse & Keyboard*: 'click 500 300', 'type hello world', 'press enter'\n"
            "• *General Chat*: Ask questions or request laptop tasks!"
        )
        return help_msg, None
    
    if text_clean.lower() in ("/screenshot", "screenshot", "take screenshot", "capture screen"):
        path = take_screenshot()
        return "Here is your laptop screen:", path

    # Intent extraction via Groq
    intent = get_intent(text_clean)
    result = execute(intent)
    
    screenshot_path = None
    if isinstance(result, dict):
        screenshot_path = result.get("screenshot_path")
        response_text = result.get("result", "Action executed.")
    else:
        response_text = str(result)
        
    return response_text, screenshot_path


def run_bot():
    if not TELEGRAM_BOT_TOKEN:
        print("\n❌ Error: TELEGRAM_BOT_TOKEN is missing in your .env file!")
        print("Please add TELEGRAM_BOT_TOKEN=your_token_here to .env to run Telegram Bot.\n")
        return

    print("🤖 Jarvis Telegram Bot is starting up...")
    print("Listening for messages on Telegram...")
    
    offset = 0
    while True:
        try:
            updates = _make_request("getUpdates", params={"offset": offset, "timeout": 30})
            if not updates.get("ok"):
                time.sleep(3)
                continue

            for update in updates.get("result", []):
                offset = update["update_id"] + 1
                message = update.get("message")
                if not message:
                    continue

                chat_id = message["chat"]["id"]
                sender = message.get("from", {}).get("username", "user")

                # Whitelist security check if chat_id specified
                if TELEGRAM_ALLOWED_CHAT_ID and str(chat_id) != str(TELEGRAM_ALLOWED_CHAT_ID):
                    print(f"⚠️ Ignored unauthorized message from Chat ID: {chat_id}")
                    send_message(chat_id, f"⛔ Unauthorized. Your Chat ID is: {chat_id}")
                    continue

                # Handle Voice Notes
                if "voice" in message:
                    send_message(chat_id, "🎙️ Transcribing voice note...")
                    file_id = message["voice"]["file_id"]
                    file_path = get_file_path(file_id)
                    if file_path:
                        local_voice_file = download_file(file_path)
                        if local_voice_file:
                            try:
                                from faster_whisper import WhisperModel
                                model = WhisperModel("large-v3", device="cpu", compute_type="int8")
                                segments, _ = model.transcribe(local_voice_file, vad_filter=True)
                                text = " ".join(seg.text for seg in segments).strip()
                                send_message(chat_id, f"🗣️ You said: *\"{text}\"*")
                                if text:
                                    reply, photo = process_command(text)
                                    if photo:
                                        send_photo(chat_id, photo, caption=reply)
                                    else:
                                        send_message(chat_id, reply)
                            except Exception as e:
                                send_message(chat_id, f"❌ Transcription error: {e}")
                    continue

                # Handle Text Messages
                text = message.get("text")
                if text:
                    print(f"📩 Received message from @{sender} (Chat ID {chat_id}): {text}")
                    reply, photo = process_command(text)
                    if photo:
                        send_photo(chat_id, photo, caption=reply)
                    else:
                        send_message(chat_id, reply)

        except KeyboardInterrupt:
            print("\nStopping bot...")
            break
        except Exception as e:
            print(f"[Bot Loop Error] {e}")
            time.sleep(3)


if __name__ == "__main__":
    run_bot()
