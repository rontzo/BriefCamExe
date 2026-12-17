"""The project's main logger. Every module, script and test logs through `logger` (no print).

This module only holds the mechanics; the values (level, format, folders) come from MainSettings.
- `setup_logging(settings)` shows the log on the console (used by main.py).
- `add_file_handler(path, settings)` / `remove_handler()` write a log file (used by the tests).
"""
import logging
import sys
from pathlib import Path

LOGGER_NAME = "components.rick_and_morty"

logger = logging.getLogger(LOGGER_NAME)
logger.setLevel(logging.DEBUG)  # handlers decide what is shown; the logger lets everything through
_console_handler = None


def _formatter(settings):
    return logging.Formatter(settings.log_format, settings.log_date_format)


def setup_logging(settings):
    """Show the log on the console. Safe to call more than once."""
    global _console_handler
    if _console_handler is None:
        _console_handler = logging.StreamHandler(sys.stdout)
        logger.addHandler(_console_handler)
    _console_handler.setFormatter(_formatter(settings))
    _console_handler.setLevel(settings.log_level)
    return logger


def add_file_handler(path, settings, level=logging.DEBUG):
    """Write the log to `path` (overwritten, folders are created). Returns the handler."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(path, mode="w", encoding="utf-8")
    handler.setLevel(level)
    handler.setFormatter(_formatter(settings))
    logger.addHandler(handler)
    return handler


def remove_handler(handler):
    logger.removeHandler(handler)
    handler.close()
