"""Speech recognition with wake-word support."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Optional

import speech_recognition as sr

from .config import LANGUAGE, WAKE_WORDS


@dataclass
class SpeechResult:
    text: str
    heard_wake_word: bool


class SpeechRecognizer:
    """Continuously listens to the microphone and converts speech to text."""

    def __init__(self, wake_words: tuple[str, ...] = WAKE_WORDS) -> None:
        self.recognizer = sr.Recognizer()
        self.wake_words = tuple(word.lower() for word in wake_words)
        self.microphone: Optional[sr.Microphone] = None

    def setup_microphone(self) -> None:
        try:
            self.microphone = sr.Microphone()
        except OSError as exc:
            raise RuntimeError("No microphone detected. Check your input device.") from exc

        # One-time ambient calibration reduces false positives in noisy rooms.
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8

    def listen_once(self, timeout: int = 5, phrase_time_limit: int = 8) -> str:
        if self.microphone is None:
            self.setup_microphone()

        assert self.microphone is not None
        with self.microphone as source:
            audio = self.recognizer.listen(
                source, timeout=timeout, phrase_time_limit=phrase_time_limit
            )

        try:
            return self.recognizer.recognize_google(audio, language=LANGUAGE).lower()
        except sr.UnknownValueError:
            return ""
        except sr.RequestError as exc:
            raise RuntimeError("Speech recognition service is unavailable.") from exc

    def parse_wake_word(self, text: str) -> SpeechResult:
        cleaned = text.lower().strip()
        for wake_word in self.wake_words:
            if cleaned.startswith(wake_word):
                command = cleaned.replace(wake_word, "", 1).strip(" ,.")
                return SpeechResult(command or cleaned, True)
        return SpeechResult(cleaned, False)

    def continuous_loop(
        self,
        on_result: Callable[[SpeechResult], None],
        on_error: Callable[[str], None],
        stop_flag: Callable[[], bool],
    ) -> None:
        self.setup_microphone()
        while not stop_flag():
            try:
                text = self.listen_once()
                if not text:
                    continue
                on_result(self.parse_wake_word(text))
            except sr.WaitTimeoutError:
                continue
            except Exception as exc:  # Keep the assistant alive after recoverable errors.
                on_error(str(exc))

