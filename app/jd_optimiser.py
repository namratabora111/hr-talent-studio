"""JD Optimiser — rewrite rough-draft JDs and surface bias issues + scorecard."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.llm import chat
from app.timing import timed

_PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "jd_optimiser.md"


def _load_system_prompt() -> str:
    return _PROMPT_PATH.read_text(encoding="utf-8")


def optimise_jd(rough_jd: str) -> dict[str, Any]:
    """Return a dict with polished_jd_markdown, summary_of_changes, bias_flags, scorecard."""
    with timed("Tab1: optimise_jd", input_chars=len(rough_jd)):
        raw = chat(
            system=_load_system_prompt(),
            user=f"Here is the rough-draft JD to optimise:\n\n---\n{rough_jd}\n---",
            temperature=0.2,
            response_format={"type": "json_object"},
        )
    return json.loads(raw)
