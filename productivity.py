"""Notes, reminders, and to-do list features."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from .config import NOTES_DIR, REMINDERS_FILE, TODOS_FILE, ensure_directories


class ProductivityManager:
    def __init__(self) -> None:
        ensure_directories()
        self._ensure_json_file(REMINDERS_FILE, [])
        self._ensure_json_file(TODOS_FILE, [])

    def _ensure_json_file(self, path: Path, default: list[dict]) -> None:
        if not path.exists():
            path.write_text(json.dumps(default, indent=2), encoding="utf-8")

    def _read_json(self, path: Path) -> list[dict]:
        return json.loads(path.read_text(encoding="utf-8"))

    def _write_json(self, path: Path, data: list[dict]) -> None:
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def create_note(self, title: str, content: str) -> str:
        safe_title = "".join(ch for ch in title if ch.isalnum() or ch in (" ", "_", "-"))
        filename = NOTES_DIR / f"{safe_title.strip() or 'note'}.txt"
        filename.write_text(content, encoding="utf-8")
        return f"Saved note {filename.name}."

    def read_notes(self) -> str:
        notes = sorted(NOTES_DIR.glob("*.txt"))
        if not notes:
            return "You do not have any notes yet."
        summaries = [f"{note.stem}: {note.read_text(encoding='utf-8')[:160]}" for note in notes]
        return "\n".join(summaries)

    def add_todo(self, item: str) -> str:
        todos = self._read_json(TODOS_FILE)
        todos.append({"item": item, "done": False, "created_at": datetime.now().isoformat()})
        self._write_json(TODOS_FILE, todos)
        return "Added that to your to-do list."

    def read_todos(self) -> str:
        todos = self._read_json(TODOS_FILE)
        open_items = [todo["item"] for todo in todos if not todo.get("done")]
        if not open_items:
            return "Your to-do list is empty."
        return "Your to-do list: " + "; ".join(open_items)

    def add_reminder(self, text: str) -> str:
        reminders = self._read_json(REMINDERS_FILE)
        reminders.append({"text": text, "created_at": datetime.now().isoformat()})
        self._write_json(REMINDERS_FILE, reminders)
        return "Reminder saved."

