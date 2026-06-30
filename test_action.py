"""Test action execution without Gemini/Groq - edit the intent below to test different actions."""
from brain.planner import execute

# Hardcode an intent to test (matches the LLM's expected output format)
intent = {"action": "open_app", "app": "brave"}
# intent = {"action": "google_search", "query": "binary search"}
# intent = {"action": "youtube_search", "query": "flutter tutorial"}

result = execute(intent)
print(result)