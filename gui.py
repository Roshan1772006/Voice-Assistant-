"""Tkinter GUI for the voice assistant."""

from __future__ import annotations

import queue
import threading
import tkinter as tk
from tkinter import ttk

import psutil

from .commands import CommandProcessor
from .speech import SpeechRecognizer, SpeechResult
from .tts import TextToSpeech


class AssistantGUI:
    """Modern, lightweight desktop interface."""

    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("AI Voice Assistant")
        self.root.geometry("900x620")
        self.root.minsize(760, 520)

        self.events: queue.Queue[tuple[str, str]] = queue.Queue()
        self.stop_requested = False
        self.recognizer = SpeechRecognizer()
        self.processor = CommandProcessor()
        self.tts = TextToSpeech()

        self.status_var = tk.StringVar(value="Idle")
        self.recognized_var = tk.StringVar(value="Say Jarvis, Assistant, or Computer.")
        self.response_var = tk.StringVar(value="Ready.")
        self.system_var = tk.StringVar(value="")

        self._build_ui()
        self._start_listener()
        self._tick()

    def _build_ui(self) -> None:
        self.root.configure(bg="#f5f7fb")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#f5f7fb")
        style.configure("TLabel", background="#f5f7fb", font=("Segoe UI", 11))
        style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"))
        style.configure("Status.TLabel", font=("Segoe UI", 13, "bold"), foreground="#0f766e")

        main = ttk.Frame(self.root, padding=24)
        main.pack(fill="both", expand=True)

        ttk.Label(main, text="AI Voice Assistant", style="Title.TLabel").pack(anchor="w")
        ttk.Label(main, textvariable=self.status_var, style="Status.TLabel").pack(anchor="w", pady=(4, 18))

        panel = ttk.Frame(main)
        panel.pack(fill="x", pady=(0, 16))
        panel.columnconfigure(0, weight=1)
        panel.columnconfigure(1, weight=1)

        self._info_box(panel, "Recognized text", self.recognized_var, 0)
        self._info_box(panel, "Assistant response", self.response_var, 1)

        ttk.Label(main, text="System status").pack(anchor="w", pady=(8, 4))
        ttk.Label(main, textvariable=self.system_var).pack(anchor="w", pady=(0, 12))

        ttk.Label(main, text="Command history").pack(anchor="w", pady=(8, 4))
        self.history = tk.Listbox(main, height=12, font=("Consolas", 10), borderwidth=0)
        self.history.pack(fill="both", expand=True)

        controls = ttk.Frame(main)
        controls.pack(fill="x", pady=(14, 0))
        self.command_entry = ttk.Entry(controls)
        self.command_entry.pack(side="left", fill="x", expand=True)
        self.command_entry.bind("<Return>", lambda _event: self._run_typed_command())
        ttk.Button(controls, text="Run Command", command=self._run_typed_command).pack(side="left", padx=8)
        # Predefined commands dropdown
        from .config import PREDEFINED_COMMANDS
        self.predefined_var = tk.StringVar(value="")
        self.predefined_combo = ttk.Combobox(
            controls,
            textvariable=self.predefined_var,
            values=list(PREDEFINED_COMMANDS.keys()),
            state="readonly",
            width=30,
        )
        self.predefined_combo.pack(side="left", padx=(8, 4))
        ttk.Button(controls, text="Run Predefined", command=self._run_predefined_command).pack(side="left")
        ttk.Button(controls, text="Stop Listening", command=self.stop).pack(side="right")
        ttk.Button(controls, text="Start Listening", command=self._start_listener).pack(side="right", padx=8)

    def _info_box(self, parent: ttk.Frame, title: str, variable: tk.StringVar, column: int) -> None:
        box = ttk.Frame(parent, padding=14)
        box.grid(row=0, column=column, sticky="nsew", padx=(0, 10) if column == 0 else (10, 0))
        ttk.Label(box, text=title, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        ttk.Label(box, textvariable=variable, wraplength=360).pack(anchor="w", pady=(6, 0))

    def _start_listener(self) -> None:
        if hasattr(self, "listener_thread") and self.listener_thread.is_alive():
            return
        self.stop_requested = False
        self.listener_thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.listener_thread.start()
        self.status_var.set("Listening")

    def _listen_loop(self) -> None:
        self.recognizer.continuous_loop(
            on_result=self._on_speech,
            on_error=lambda message: self.events.put(("error", message)),
            stop_flag=lambda: self.stop_requested,
        )

    def _on_speech(self, result: SpeechResult) -> None:
        self.events.put(("heard", result.text))
        if not result.heard_wake_word and not self.processor.pending_action:
            if not self._looks_like_command(result.text):
                return
        output = self.processor.process(result.text, result.heard_wake_word)
        self.events.put(("response", output.response))
        self.tts.speak(output.response)

    def _looks_like_command(self, text: str) -> bool:
        command = text.lower().strip()
        command_starters = (
            "open ",
            "launch ",
            "start ",
            "close ",
            "terminate ",
            "force close ",
            "go to ",
            "search ",
            "google ",
            "wikipedia ",
            "tell ",
            "weather",
            "latest news",
            "battery",
            "cpu",
            "ram",
            "memory",
            "volume",
            "mute",
            "unmute",
            "brightness",
            "create folder ",
            "delete folder ",
            "search files ",
            "create note ",
            "read notes",
            "add todo ",
            "read todo",
            "set reminder ",
            "ask ai ",
            "list commands",
            "show commands",
            "what can you do",
            "help",
        )
        return command.startswith(command_starters) or command in {"time", "date", "news"}

    def _run_typed_command(self) -> None:
        command = self.command_entry.get().strip()
        if not command:
            return
        self.command_entry.delete(0, tk.END)
        self.events.put(("heard", command))
        output = self.processor.process(command, wake_word_used=True)
        self.events.put(("response", output.response))
        self.tts.speak(output.response)

    def _run_predefined_command(self) -> None:
        from .config import PREDEFINED_COMMANDS

        label = self.predefined_var.get()
        if not label:
            return
        command = PREDEFINED_COMMANDS.get(label)
        if not command:
            return
        # show as if heard and process
        self.events.put(("heard", command))
        output = self.processor.process(command, wake_word_used=True)
        self.events.put(("response", output.response))
        self.tts.speak(output.response)

    def _tick(self) -> None:
        while not self.events.empty():
            event, message = self.events.get()
            if event == "heard":
                self.recognized_var.set(message)
                self.history.insert(0, f"You: {message}")
            elif event == "response":
                self.response_var.set(message)
                self.history.insert(0, f"Assistant: {message}")
            elif event == "error":
                self.response_var.set(message)
                self.history.insert(0, f"Error: {message}")

        self.system_var.set(
            f"CPU {psutil.cpu_percent():.0f}% | RAM {psutil.virtual_memory().percent:.0f}%"
        )
        self.root.after(1000, self._tick)

    def stop(self) -> None:
        self.stop_requested = True
        self.status_var.set("Stopped")

    def run(self) -> None:
        self.root.protocol("WM_DELETE_WINDOW", self._close)
        self.root.mainloop()

    def _close(self) -> None:
        self.stop()
        self.root.destroy()
