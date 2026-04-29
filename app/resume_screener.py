"""Resume Screener — assess candidates against a JD + scorecard, then audit the shortlist."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.llm import chat
from app.timing import timed

_PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"
_SCREENER_PROMPT = _PROMPTS_DIR / "resume_screener.md"
_BIAS_REVIEW_PROMPT = _PROMPTS_DIR / "screening_bias_review.md"


def _build_screening_input(jd: str, scorecard: dict[str, Any] | None, cv: str) -> str:
    parts = ["## ROLE — JOB DESCRIPTION", jd.strip()]
    if scorecard:
        parts.append("\n## SCORECARD")
        parts.append(json.dumps(scorecard, indent=2))
    parts.append("\n## CANDIDATE CV")
    parts.append(cv.strip())
    return "\n\n".join(parts)


def screen_candidate(
    jd: str,
    scorecard: dict[str, Any] | None,
    cv: str,
) -> dict[str, Any]:
    with timed("Tab2: screen_candidate", cv_chars=len(cv)):
        raw = chat(
            system=_SCREENER_PROMPT.read_text(encoding="utf-8"),
            user=_build_screening_input(jd, scorecard, cv),
            temperature=0.2,
            response_format={"type": "json_object"},
        )
    return json.loads(raw)


def review_shortlist_bias(
    scorecard: dict[str, Any] | None,
    assessments: list[dict[str, Any]],
) -> dict[str, Any]:
    """Aggregate audit pass over all candidate assessments."""
    summary_input = {
        "scorecard": scorecard or {},
        "candidates": [
            {
                "candidate_name": a.get("candidate_name"),
                "overall_fit_score": a.get("overall_fit_score"),
                "recommendation": a.get("recommendation"),
                "one_line_summary": a.get("one_line_summary"),
                "strengths_count": len(a.get("strengths", []) or []),
                "gaps_count": len(a.get("gaps", []) or []),
                "risks_or_context": [r.get("label") for r in a.get("risks_or_context", []) or []],
            }
            for a in assessments
        ],
    }

    with timed("Tab2: review_shortlist_bias", candidates=len(assessments)):
        raw = chat(
            system=_BIAS_REVIEW_PROMPT.read_text(encoding="utf-8"),
            user=json.dumps(summary_input, indent=2),
            temperature=0.2,
            response_format={"type": "json_object"},
        )
    return json.loads(raw)
