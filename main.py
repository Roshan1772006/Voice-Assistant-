"""Entry point for the AI voice assistant."""

from __future__ import annotations

from assistant.config import ensure_directories
from assistant.gui import AssistantGUI


def main() -> None:
    ensure_directories()
    app = AssistantGUI()
    app.run()


if __name__ == "__main__":
    main()

