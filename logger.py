"""Command logging utilities."""

from __future__ import annotations

import logging

from .config import COMMAND_LOG, ensure_directories


def setup_logger() -> logging.Logger:
    ensure_directories()
    logger = logging.getLogger("voice_assistant")
    logger.setLevel(logging.INFO)
    if logger.handlers:
        return logger

    handler = logging.FileHandler(COMMAND_LOG, encoding="utf-8")
    handler.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    )
    logger.addHandler(handler)
    return logger


LOGGER = setup_logger()

