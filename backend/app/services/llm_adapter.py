"""Thin adapter over the prototype `app/*` domain modules.

All LLM-touching functions go through here so tests can monkey-patch a single
module rather than each domain module individually.
"""

from __future__ import annotations

from typing import Any

from app import (  # type: ignore[import-not-found]
    hiring_decision as _hd,
    interview_kit as _ik,
    jd_optimiser as _jd,
    onboarding_plan as _onb,
    resume_screener as _rs,
)

from ..core.errors import ModelOutputError


def _safe(fn, *args, **kwargs) -> dict[str, Any]:
    try:
        result = fn(*args, **kwargs)
    except Exception as exc:  # noqa: BLE001
        raise ModelOutputError(f"Model call failed: {type(exc).__name__}: {exc}") from exc
    if not isinstance(result, dict):
        raise ModelOutputError(
            f"Model call returned {type(result).__name__}, expected dict."
        )
    return result


def optimise_jd(rough_jd: str) -> dict[str, Any]:
    return _safe(_jd.optimise_jd, rough_jd)


def screen_candidate(jd: str, scorecard: dict | None, cv: str) -> dict[str, Any]:
    return _safe(_rs.screen_candidate, jd, scorecard, cv)


def review_shortlist_bias(scorecard: dict | None, assessments: list[dict]) -> dict[str, Any]:
    return _safe(_rs.review_shortlist_bias, scorecard, assessments)


def generate_interview_kit(
    jd: str, scorecard: dict | None, cv: str, assessment: dict
) -> dict[str, Any]:
    return _safe(_ik.generate_interview_kit, jd, scorecard, cv, assessment)


def synthesise_decision(
    jd: str,
    scorecard: dict | None,
    cv: str,
    screening_assessment: dict,
    panel_notes: str,
) -> dict[str, Any]:
    return _safe(
        _hd.synthesise_decision, jd, scorecard, cv, screening_assessment, panel_notes
    )


def build_onboarding_plan(
    jd: str,
    scorecard: dict | None,
    cv: str,
    screening_assessment: dict,
    hiring_decision: dict | None,
    start_date: str,
    team_roster: str,
) -> dict[str, Any]:
    return _safe(
        _onb.build_onboarding_plan,
        jd,
        scorecard,
        cv,
        screening_assessment,
        hiring_decision,
        start_date,
        team_roster,
    )


def load_team_roster() -> str:
    return _onb.load_team_roster()
