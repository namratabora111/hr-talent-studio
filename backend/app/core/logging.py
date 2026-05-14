"""Operational logging helper. Uses a project-local file plus stderr stream.

Sensitive fields (CV bodies, candidate PII, full prompts) MUST NOT be logged here —
log identifiers, durations, and outcomes only.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

from .config import BACKEND_ROOT

_LOG_DIR = BACKEND_ROOT.parent / "logs"
_LOG_DIR.mkdir(exist_ok=True)
_LOG_FILE = _LOG_DIR / "backend.log"

_FORMAT = "%(asctime)s  %(levelname)-7s  %(name)s  %(message)s"


def configure_logging(level: str = "INFO") -> None:
    root = logging.getLogger("hr-talent.backend")
    if root.handlers:
        return
    root.setLevel(level.upper())

    file_handler = logging.FileHandler(_LOG_FILE, mode="a", encoding="utf-8")
    file_handler.setFormatter(logging.Formatter(_FORMAT))
    root.addHandler(file_handler)

    stream_handler = logging.StreamHandler(stream=sys.stderr)
    stream_handler.setFormatter(logging.Formatter(_FORMAT))
    root.addHandler(stream_handler)
    root.propagate = False


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(f"hr-talent.backend.{name}")


def log_file_path() -> Path:
    return _LOG_FILE
