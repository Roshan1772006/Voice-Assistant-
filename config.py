"""Configuration for the voice assistant.

Most settings can be overridden with environment variables so the code can be
shared without exposing private API keys or security phrases.
"""

from __future__ import annotations

import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"
NOTES_DIR = DATA_DIR / "notes"
REMINDERS_FILE = DATA_DIR / "reminders.json"
TODOS_FILE = DATA_DIR / "todos.json"
COMMAND_LOG = LOG_DIR / "commands.log"

WAKE_WORDS = ("jarvis", "assistant", "computer")
LANGUAGE = "en-US"

# Speech settings.
TTS_RATE = int(os.getenv("ASSISTANT_TTS_RATE", "175"))
TTS_VOLUME = float(os.getenv("ASSISTANT_TTS_VOLUME", "0.9"))
TTS_VOICE_INDEX = int(os.getenv("ASSISTANT_TTS_VOICE_INDEX", "0"))

# Security settings. Change these before serious use.
OWNER_NAME = os.getenv("ASSISTANT_OWNER", "User")
AUTH_PHRASE = os.getenv("ASSISTANT_AUTH_PHRASE", "authorize jarvis")
REQUIRE_AUTH = os.getenv("ASSISTANT_REQUIRE_AUTH", "false").lower() == "true"

# OpenAI-compatible chat settings.
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")

COMMON_WEBSITES = {
    "youtube": "https://www.youtube.com",
    "gmail": "https://mail.google.com",
    "github": "https://github.com",
    "chatgpt": "https://chatgpt.com",
    "google": "https://www.google.com",
}

# A small set of predefined, commonly used spoken commands for quick testing
# Key: display label, Value: command text processed by CommandProcessor
PREDEFINED_COMMANDS = {
    "Open YouTube": "open youtube",
    "Open Gmail": "open gmail",
    "What's the time": "what time is it",
    "What's the date": "what is the date",
    "Search Python tutorials": "search python tutorials",
    "Read latest news": "latest news",
}

WINDOWS_FOLDERS = {
    "downloads": str(Path.home() / "Downloads"),
    "documents": str(Path.home() / "Documents"),
    "desktop": str(Path.home() / "Desktop"),
}

# Friendly names mapped to executable names or launch commands.
APP_COMMANDS = {
    "chrome": ["chrome"],
    "google chrome": ["chrome"],
    "edge": ["msedge"],
    "microsoft edge": ["msedge"],
    "firefox": ["firefox"],
    "notepad": ["notepad"],
    "calculator": ["calc"],
    "calc": ["calc"],
    "vs code": ["code"],
    "visual studio code": ["code"],
    "command prompt": ["cmd"],
    "cmd": ["cmd"],
    "file explorer": ["explorer"],
    "explorer": ["explorer"],
    "spotify": ["spotify"],
    "whatsapp": ["WhatsApp"],
    "whatsapp desktop": ["WhatsApp"],
}

APP_PROCESSES = {
    "chrome": "chrome.exe",
    "edge": "msedge.exe",
    "firefox": "firefox.exe",
    "notepad": "notepad.exe",
    "calculator": "CalculatorApp.exe",
    "calc": "CalculatorApp.exe",
    "vs code": "Code.exe",
    "visual studio code": "Code.exe",
    "command prompt": "cmd.exe",
    "cmd": "cmd.exe",
    "file explorer": "explorer.exe",
    "explorer": "explorer.exe",
    "spotify": "Spotify.exe",
    "whatsapp": "WhatsApp.exe",
    "whatsapp desktop": "WhatsApp.exe",
}

CRITICAL_ACTIONS = {
    "shutdown",
    "restart",
    "sleep",
    "lock",
    "delete_folder",
    "terminate_app",
}


def ensure_directories() -> None:
    """Create runtime folders used for logs, notes, reminders, and to-do lists."""
    for folder in (DATA_DIR, LOG_DIR, NOTES_DIR):
        folder.mkdir(parents=True, exist_ok=True)

