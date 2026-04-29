"""Interview Kit Generator — tailored questions, rubric, candidate email, manager brief."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.llm import chat
from app.timing import timed

_PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "interview_kit.md"


def generate_interview_kit(
    jd: str,
    scorecard: dict[str, Any] | None,
    cv: str,
    assessment: dict[str, Any],
) -> dict[str, Any]:
    user_payload = {
        "job_description": jd.strip(),
        "scorecard": scorecard or {},
        "candidate_cv": cv.strip(),
        "screening_assessment": assessment,
    }
    with timed("Tab3: generate_interview_kit",
               candidate=assessment.get("candidate_name", "?")):
        raw = chat(
            system=_PROMPT_PATH.read_text(encoding="utf-8"),
            user=json.dumps(user_payload, indent=2),
            temperature=0.3,
            response_format={"type": "json_object"},
        )
    return json.loads(raw)
