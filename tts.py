"""Text-to-speech service powered by pyttsx3."""

from __future__ import annotations

import queue
import threading
from typing import Iterable

import pyttsx3

from .config import TTS_RATE, TTS_VOICE_INDEX, TTS_VOLUME


class TextToSpeech:
    """Threaded TTS wrapper so speaking does not freeze the GUI."""

    def __init__(
        self,
        rate: int = TTS_RATE,
        volume: float = TTS_VOLUME,
        voice_index: int = TTS_VOICE_INDEX,
    ) -> None:
        self.engine = pyttsx3.init()
        self.queue: queue.Queue[str] = queue.Queue()
        self.worker = threading.Thread(target=self._run, daemon=True)
        self.set_rate(rate)
        self.set_volume(volume)
        self.set_voice(voice_index)
        self.worker.start()

    def _run(self) -> None:
        while True:
            text = self.queue.get()
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            finally:
                self.queue.task_done()

    def speak(self, text: str) -> None:
        print(f"Assistant: {text}")
        self.queue.put(text)

    def set_rate(self, rate: int) -> None:
        self.engine.setProperty("rate", rate)

    def set_volume(self, volume: float) -> None:
        self.engine.setProperty("volume", max(0.0, min(volume, 1.0)))

    def set_voice(self, voice_index: int) -> None:
        voices = self.engine.getProperty("voices")
        if voices:
            self.engine.setProperty("voice", voices[voice_index % len(voices)].id)

    def list_voices(self) -> Iterable[str]:
        return [voice.name for voice in self.engine.getProperty("voices")]

