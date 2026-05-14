"""Onboarding Plan — personalised 30/60/90 + buddy match + welcome comms."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.llm import chat
from app.timing import timed

_PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "onboarding_plan.md"
_TEAM_ROSTER_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "team_roster" / "hr_talent_sydney_team.md"
)


def load_team_roster() -> str:
    return _TEAM_ROSTER_PATH.read_text(encoding="utf-8")


def build_onboarding_plan(
    jd: str,
    scorecard: dict[str, Any] | None,
    cv: str,
    screening_assessment: dict[str, Any],
    hiring_decision: dict[str, Any] | None,
    start_date: str,
    team_roster: str,
) -> dict[str, Any]:
    user_payload = {
        "job_description": jd.strip(),
        "scorecard": scorecard or {},
        "candidate_cv": cv.strip(),
        "screening_assessment": screening_assessment,
        "hiring_decision": hiring_decision or {},
        "start_date": start_date,
        "team_roster": team_roster.strip(),
    }
    with timed("Tab5: build_onboarding_plan",
               candidate=screening_assessment.get("candidate_name", "?"),
               start_date=start_date):
        raw = chat(
            system=_PROMPT_PATH.read_text(encoding="utf-8"),
            user=json.dumps(user_payload, indent=2),
            temperature=0.3,
            response_format={"type": "json_object"},
        )
    return json.loads(raw)
