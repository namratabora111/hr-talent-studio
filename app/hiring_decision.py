"""Hiring Decision & Offer — synthesise panel notes into a decision + comms."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.llm import chat
from app.timing import timed

_PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "hiring_decision.md"


def synthesise_decision(
    jd: str,
    scorecard: dict[str, Any] | None,
    cv: str,
    screening_assessment: dict[str, Any],
    panel_notes: str,
) -> dict[str, Any]:
    user_payload = {
        "job_description": jd.strip(),
        "scorecard": scorecard or {},
        "candidate_cv": cv.strip(),
        "screening_assessment": screening_assessment,
        "interview_panel_notes": panel_notes.strip(),
    }
    with timed("Tab4: synthesise_decision",
               candidate=screening_assessment.get("candidate_name", "?"),
               panel_notes_chars=len(panel_notes)):
        raw = chat(
            system=_PROMPT_PATH.read_text(encoding="utf-8"),
            user=json.dumps(user_payload, indent=2),
            temperature=0.2,
            response_format={"type": "json_object"},
        )
    return json.loads(raw)
