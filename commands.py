"""Natural-language command processing."""

from __future__ import annotations

from dataclasses import dataclass

from .actions import ActionExecutor
from .ai_chat import AIChatClient
from .config import APP_COMMANDS, COMMON_WEBSITES, CRITICAL_ACTIONS, WINDOWS_FOLDERS
from .logger import LOGGER
from .security import SecurityManager


FILLER_WORDS = {
    "the",
    "a",
    "an",
    "app",
    "application",
    "program",
    "software",
    "website",
    "site",
    "pc",
    "computer",
    "please",
}


@dataclass
class CommandResult:
    response: str
    needs_confirmation: bool = False
    pending_action: tuple[str, str] | None = None


class CommandProcessor:
    """Converts recognized English text into assistant actions."""

    def __init__(self) -> None:
        self.actions = ActionExecutor()
        self.chat = AIChatClient()
        self.security = SecurityManager()
        self.pending_action: tuple[str, str] | None = None

    def process(self, text: str, wake_word_used: bool = True) -> CommandResult:
        command = self._normalize_command(text)
        LOGGER.info("recognized=%s wake_word=%s", command, wake_word_used)

        if not command:
            return CommandResult("I heard the wake word. What should I do?")

        if command in {"yes", "confirm", "confirmed", "do it"} and self.pending_action:
            action, payload = self.pending_action
            self.pending_action = None
            return CommandResult(self._execute_critical(action, payload))

        if command in {"no", "cancel", "stop"} and self.pending_action:
            self.pending_action = None
            return CommandResult("Cancelled.")

        if self.security.authenticate_text(command):
            return CommandResult("Authorization accepted.")

        interpreted = self._interpret(command)
        LOGGER.info("response=%s", interpreted.response)
        return interpreted

    def _interpret(self, command: str) -> CommandResult:
        if command in {
            "help",
            "list commands",
            "show commands",
            "what can you do",
            "available commands",
        }:
            return CommandResult(self._command_help())

        direct_action = self._direct_action_from_sentence(command)
        if direct_action:
            return direct_action

        for prefix in ("open ", "launch ", "start "):
            if command.startswith(prefix):
                target = self._clean_target(command.replace(prefix, "", 1))
                app = self._find_known_target(target, APP_COMMANDS)
                site = self._find_known_target(target, COMMON_WEBSITES)
                if app:
                    return CommandResult(self.actions.open_application(app))
                if site:
                    return CommandResult(self.actions.open_website(site))
                folder = self._find_known_target(target, WINDOWS_FOLDERS)
                if folder:
                    return CommandResult(self.actions.open_folder(folder))
                if target in {"study folder", "project folder", "study", "project"}:
                    return CommandResult(self.actions.open_folder("documents"))
                return CommandResult(self.actions.google_search(target))

        for prefix in ("close ", "terminate ", "force close "):
            if command.startswith(prefix):
                target = self._clean_target(command.replace(prefix, "", 1))
                app = self._find_known_target(target, APP_COMMANDS) or target
                site = self._find_known_target(target, COMMON_WEBSITES)
                if site and prefix == "close ":
                    return CommandResult(self.actions.close_website_tab(site))
                force = prefix in {"terminate ", "force close "}
                if force:
                    return self._confirm("terminate_app", app)
                return CommandResult(self.actions.close_application(app))

        if command == "close":
            return CommandResult(self.actions.close_website_tab())

        if command.startswith("go to "):
            site_text = self._clean_target(command.replace("go to ", "", 1))
            site = self._find_known_target(site_text, COMMON_WEBSITES)
            return CommandResult(self.actions.open_website(site) if site else self.actions.google_search(site_text))

        if command.startswith("search wikipedia for ") or command.startswith("search on wikipedia for "):
            topic = command.replace("search on wikipedia for ", "", 1).replace("search wikipedia for ", "", 1)
            return CommandResult(self.actions.wikipedia_summary(topic))
        if command.startswith("wikipedia "):
            return CommandResult(self.actions.wikipedia_summary(command.replace("wikipedia ", "", 1)))
        if command.startswith("search youtube for "):
            return CommandResult(self.actions.youtube_search(command.replace("search youtube for ", "", 1)))
        if command.startswith("search ") or command.startswith("google "):
            query = command.replace("search ", "", 1).replace("google ", "", 1)
            return CommandResult(self.actions.google_search(query))

        if "time" in command or command in {"current time", "what time is it"}:
            return CommandResult(self.actions.current_time())
        if "date" in command or command in {"today", "current date"}:
            return CommandResult(self.actions.current_date())
        if "weather" in command:
            location = command.replace("weather", "").replace("in", "").strip()
            return CommandResult(self.actions.weather(location))
        if "news" in command or "headlines" in command:
            return CommandResult(self.actions.news())

        if "battery" in command:
            return CommandResult(self.actions.system_status("battery"))
        if "cpu" in command:
            return CommandResult(self.actions.system_status("cpu"))
        if "ram" in command or "memory" in command:
            return CommandResult(self.actions.system_status("ram"))

        if "shutdown" in command:
            return self._confirm("shutdown", "")
        if "restart" in command:
            return self._confirm("restart", "")
        if "sleep" in command:
            return self._confirm("sleep", "")
        if "lock" in command:
            return self._confirm("lock", "")

        if "mute" in command or "unmute" in command:
            return CommandResult(self.actions.volume_control("mute"))
        if "volume up" in command or "increase volume" in command:
            return CommandResult(self.actions.volume_control("up"))
        if "volume down" in command or "decrease volume" in command:
            return CommandResult(self.actions.volume_control("down"))
        if "brightness up" in command or "increase brightness" in command:
            return CommandResult(self.actions.brightness_control("up"))
        if "brightness down" in command or "decrease brightness" in command:
            return CommandResult(self.actions.brightness_control("down"))

        for folder in ("downloads", "documents", "desktop"):
            if f"open {folder}" in command or f"open {folder} folder" in command:
                return CommandResult(self.actions.open_folder(folder))
        if command.startswith("create folder "):
            name = self._clean_target(command.replace("create folder ", "", 1))
            return CommandResult(self.actions.create_folder(name))
        if command.startswith("delete folder "):
            name = self._clean_target(command.replace("delete folder ", "", 1))
            return self._confirm("delete_folder", name)
        if command.startswith("search files for "):
            return CommandResult(self.actions.search_files(command.replace("search files for ", "", 1)))

        if command.startswith("create note "):
            content = command.replace("create note ", "", 1)
            return CommandResult(self.actions.productivity.create_note("voice note", content))
        if "read notes" in command:
            return CommandResult(self.actions.productivity.read_notes())
        if command.startswith("add todo "):
            return CommandResult(self.actions.productivity.add_todo(command.replace("add todo ", "", 1)))
        if "read todo" in command or "read to-do" in command:
            return CommandResult(self.actions.productivity.read_todos())
        if command.startswith("set reminder "):
            return CommandResult(self.actions.productivity.add_reminder(command.replace("set reminder ", "", 1)))
        if "open study folder" in command:
            return CommandResult(self.actions.open_folder("documents"))
        if "open project folder" in command:
            return CommandResult(self.actions.open_folder("documents"))

        if command.startswith("ask ai "):
            return CommandResult(self.chat.ask(command.replace("ask ai ", "", 1)))
        return self._fallback_action(command)

    def _direct_action_from_sentence(self, command: str) -> CommandResult | None:
        """Execute commands even when users phrase them conversationally."""
        app = self._find_known_target(command, APP_COMMANDS)
        site = self._find_known_target(command, COMMON_WEBSITES)
        folder = self._find_known_target(command, WINDOWS_FOLDERS)

        if self._contains_any(command, ("close", "exit", "quit")):
            if site:
                return CommandResult(self.actions.close_website_tab(site))
            if app:
                return CommandResult(self.actions.close_application(app))

        if self._contains_any(command, ("terminate", "force close", "kill")) and app:
            return self._confirm("terminate_app", app)

        if self._contains_any(command, ("open", "launch", "start", "run")):
            if app:
                return CommandResult(self.actions.open_application(app))
            if site:
                return CommandResult(self.actions.open_website(site))
            if folder:
                return CommandResult(self.actions.open_folder(folder))

        if self._contains_any(command, ("search", "google", "find online", "look up")):
            cleaned = command
            for phrase in ("search for", "search", "google", "find online", "look up"):
                cleaned = cleaned.replace(phrase, "")
            return CommandResult(self.actions.google_search(self._clean_target(cleaned) or command))

        return None

    def _fallback_action(self, command: str) -> CommandResult:
        """Last resort for unsupported but non-critical commands."""
        question_words = ("what", "why", "how", "explain", "who", "when", "where")
        if command.startswith(question_words):
            return CommandResult(self.chat.ask(command))
        return CommandResult(
            self.actions.google_search(command)
            + " I did not find a direct desktop action, so I searched it."
        )

    def _normalize_command(self, text: str) -> str:
        """Normalize common recognition punctuation and spacing quirks."""
        normalized = text.lower().strip()
        for char in ",.!?;:":
            normalized = normalized.replace(char, " ")
        return " ".join(normalized.split())

    def _clean_target(self, target: str) -> str:
        """Remove filler words that users naturally add around command targets."""
        words = [word for word in self._normalize_command(target).split() if word not in FILLER_WORDS]
        return " ".join(words).strip()

    def _find_known_target(self, text: str, known: dict[str, object]) -> str | None:
        """Find an exact or contained app/site name, preferring longer aliases."""
        cleaned = self._clean_target(text)
        if cleaned in known:
            return cleaned
        for name in sorted(known, key=len, reverse=True):
            if name in cleaned:
                return name
        return None

    def _contains_any(self, text: str, phrases: tuple[str, ...]) -> bool:
        return any(phrase in text for phrase in phrases)

    def _command_help(self) -> str:
        """Return a compact spoken command list."""
        return (
            "You can say: open Chrome, launch VS Code, close Calculator, "
            "terminate Spotify, open YouTube, go to GitHub, search Python tutorials, "
            "search Wikipedia for a topic, tell me the time, tell me the date, "
            "weather in your city, latest news, battery status, CPU usage, RAM usage, "
            "volume up, volume down, mute, open Downloads, create folder, search files, "
            "create note, read notes, add todo, read todo list, set reminder, "
            "or ask AI a question."
        )

    def _confirm(self, action: str, payload: str) -> CommandResult:
        if action in CRITICAL_ACTIONS and not self.security.is_authorized():
            return CommandResult(self.security.confirmation_required_message(action))
        self.pending_action = (action, payload)
        readable = f"{action.replace('_', ' ')} {payload}".strip()
        return CommandResult(
            f"Please say confirm if you want me to {readable}.",
            needs_confirmation=True,
            pending_action=self.pending_action,
        )

    def _execute_critical(self, action: str, payload: str) -> str:
        if action in {"shutdown", "restart", "sleep", "lock"}:
            return self.actions.system_control(action)
        if action == "delete_folder":
            return self.actions.delete_folder(payload)
        if action == "terminate_app":
            return self.actions.close_application(payload, force=True)
        return "Unknown critical action."
