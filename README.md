# Jarvis 🧠🎙️

A desktop AI voice assistant that listens, understands, and acts — built from scratch by wiring together best-in-class models instead of training anything custom.

> Say "Jarvis, open Brave" and watch it happen.

---

## How It Works

🎤 Microphone
     ↓
🗣️  Speech Recognition (faster-whisper)
     ↓
📝  User Command (text)
     ↓
🧠  Groq (Llama 3.3 70B) — Intent Extraction
     ↓
⚙️  Python Action Engine
     ↓
💻  Windows executes the action

Each module does exactly one job. Speech becomes text. Text becomes structured intent. Intent becomes an action. No magic, no monoliths — just a clean pipeline.

---

## Philosophy

- **Don't reinvent the wheel.** Use existing best-in-class models (Whisper for speech, an LLM for reasoning) instead of training anything from scratch.
- **Compose, don't bloat.** Intelligence emerges from connecting small, focused modules — not from one giant script.
- **One module, one responsibility.** Speech recognition doesn't know about actions. The LLM doesn't touch the microphone. Each piece is independently testable.

---

## Features (Level 1)

- 🎯 Wake-word activation ("Jarvis")
- 🗣️ Real-time speech-to-text via local Whisper model
- 🧠 Natural language → structured intent via Groq's free, fast LLM API
- 🚀 Open any installed application
- 🔍 Search Google, ChatGPT, or YouTube by voice

**Example commands:**
- "Jarvis, open VS Code"
- "Jarvis, open Brave"
- "Jarvis, search Google for binary search"
- "Jarvis, search YouTube for Flutter tutorial"

---

## Tech Stack

| Layer | Tool |
|---|---|
| Language | Python 3.12+ |
| Speech-to-Text | faster-whisper (local, no PyAudio dependency) |
| Audio Capture | sounddevice + soundfile |
| Reasoning / Intent | Groq API (Llama 3.3 70B) — OpenAI-compatible, free tier |
| Desktop Automation | subprocess, webbrowser |
| Config | python-dotenv |

---

## Project Structure

Jarvis/
│
├── main.py              # Entry point — runs the full voice pipeline
├── config.py             # Loads environment variables
├── requirements.txt
├── .env.example
│
├── speech/
│   └── whisper.py         # Mic → text (sounddevice + faster-whisper)
│
├── brain/
│   ├── grok.py            # Text → structured JSON intent (Groq API)
│   └── planner.py         # Routes intent → correct action handler
│
├── actions/
│   ├── apps.py             # Opens installed applications
│   ├── browser.py          # Google / ChatGPT / YouTube search
│   └── system.py           # Reserved for future system-level actions
│
├── memory/                # Reserved for future conversation memory
└── ui/                     # Reserved for future Leon visual companion

---

## Setup

### 1. Clone the repo
git clone https://github.com/yourusername/jarvis.git
cd jarvis

### 2. Create a virtual environment
python -m venv venv
venv\Scripts\activate        # Windows

### 3. Install dependencies
pip install -r requirements.txt

Note: Skips PyAudio entirely (notoriously painful to build on Windows). Uses sounddevice instead, which ships prebuilt wheels.

### 4. Get a free Groq API key
1. Sign up at console.groq.com/keys
2. Create an API key (starts with gsk_)

### 5. Configure environment variables
copy .env.example .env

Edit .env:
GROQ_API_KEY=gsk_your_key_here

### 6. Run it
python main.py

Speak: "Jarvis, open Brave" and watch the magic happen.

---

## Testing Individual Modules

Test speech recognition alone:
python -m speech.whisper

Test intent extraction alone:
python test_grok.py

Test action execution alone (no mic/LLM needed):
python test_action.py

---

## Roadmap

### ✅ Level 1 — Core Pipeline (current)
Voice-controlled app launching and web search.

### 🔜 Level 2
Files, calculator, Spotify, notes.

### 🔜 Level 3
Calendar, reminders, email, PDF summarizer.

### 🔜 Level 4
Leon visual companion (PySide6), conversation memory (SQLite).

### 🔜 Level 5
Vision, screen understanding, multi-step planning, local LLM support.

---

## Notes

- Whisper model auto-downloads on first run (small.en, ~500MB) — needs internet the first time only.
- Microphone silence threshold may need tuning per-device — see speech/whisper.py's SILENCE_THRESHOLD.
- actions/apps.py maps app names to executable paths — installed-app locations vary by machine, so update APP_MAP for your setup.

---

## License

MIT — do whatever you want with it.
