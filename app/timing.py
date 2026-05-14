"""File-based timing log — wraps any callable in `with timed(label): ...`.

Writes to `logs/timings.log` in the project root. One line per START / DONE / ERROR.
"""

from __future__ import annotations

import logging
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

_LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
_LOG_FILE = _LOG_DIR / "timings.log"
_LOG_DIR.mkdir(exist_ok=True)

_logger = logging.getLogger("hr-talent.timing")
if not _logger.handlers:
    _logger.setLevel(logging.INFO)
    _handler = logging.FileHandler(_LOG_FILE, mode="a", encoding="utf-8")
    _handler.setFormatter(
        logging.Formatter(
            "%(asctime)s.%(msecs)03d  %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )
    _logger.addHandler(_handler)
    _logger.propagate = False


def _format_extras(extras: dict[str, object]) -> str:
    if not extras:
        return ""
    return "  " + "  ".join(f"{k}={v}" for k, v in extras.items())


@contextmanager
def timed(label: str, **extras: object) -> Iterator[None]:
    """Log START / DONE (with elapsed seconds) for any block of work.

    Usage:
        with timed("Tab1: optimise_jd"):
            ...
        with timed("Tab2: screen_candidate", candidate="Sarah Chen"):
            ...
    """
    thread_id = threading.get_ident()
    extras_str = _format_extras(extras)
    _logger.info(f"START  {label}  thread={thread_id}{extras_str}")
    t0 = time.perf_counter()
    try:
        yield
    except Exception as exc:  # noqa: BLE001
        elapsed = time.perf_counter() - t0
        _logger.info(
            f"ERROR  {label}  thread={thread_id}  elapsed={elapsed:.2f}s  "
            f"err={type(exc).__name__}: {exc}{extras_str}"
        )
        raise
    else:
        elapsed = time.perf_counter() - t0
        _logger.info(
            f"DONE   {label}  thread={thread_id}  elapsed={elapsed:.2f}s{extras_str}"
        )


def log_file_path() -> Path:
    return _LOG_FILE
