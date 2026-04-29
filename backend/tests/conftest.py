"""Pytest fixtures: in-memory DB + LLM stub.

Tests never make a real Azure OpenAI call. The `llm` fixture replaces
`backend.app.services.llm_adapter` callables with deterministic stubs so the
full orchestrator path runs offline.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.models import db as db_module
from backend.app.services import llm_adapter


@pytest.fixture(autouse=True)
def _isolated_db() -> Iterator[None]:
    db_module.reset_for_tests("sqlite+pysqlite:///:memory:")
    yield


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(app) as c:
        yield c


@pytest.fixture
def actor_headers() -> dict[str, str]:
    return {"X-Actor-Id": "rec-1", "X-Actor-Role": "recruiter"}


def _stub_jd_output() -> dict[str, Any]:
    return {
        "polished_jd_markdown": "# Senior Backend Engineer\n\nGreat role.",
        "summary_of_changes": "Tightened tone; removed gendered language.",
        "bias_flags": [
            {
                "original_phrase": "rockstar",
                "category": "Culture-fit",
                "issue": "Aggressive culture-fit language.",
                "rewrite": "skilled engineer",
            }
        ],
        "scorecard": {
            "must_haves": [
                {
                    "criterion": "Python depth",
                    "why_it_matters": "Service is in Python.",
                    "evidence_signal": "Years of Python in CV.",
                }
            ],
            "nice_to_haves": [
                {
                    "criterion": "FastAPI",
                    "why_it_matters": "We use it.",
                    "evidence_signal": "Past FastAPI projects.",
                }
            ],
        },
    }


def _stub_candidate(payload_name: str = "Sarah Chen") -> dict[str, Any]:
    return {
        "candidate_name": payload_name,
        "overall_fit_score": 0.82,
        "recommendation": "advance",
        "one_line_summary": "Strong Python depth, ships well-tested code.",
        "strengths": ["Python", "Testing"],
        "gaps": ["No FastAPI yet"],
        "risks_or_context": [],
    }


def _stub_bias_review() -> dict[str, Any]:
    return {
        "summary": "Shortlist looks balanced.",
        "fairness_flags": [],
        "recommendations": ["Document panel composition"],
    }


def _stub_interview_kit() -> dict[str, Any]:
    return {
        "behavioural_questions": [
            {
                "question_id": "b1",
                "competency": "ownership",
                "question": "Tell me about a time you owned a system end-to-end.",
                "follow_ups": ["What went wrong?"],
                "rubric_levels": ["below_bar", "at_bar", "above_bar"],
            }
        ],
        "technical_questions": [
            {
                "question_id": "t1",
                "competency": "system design",
                "question": "Design a rate limiter.",
                "follow_ups": [],
                "rubric_levels": ["below_bar", "at_bar", "above_bar"],
            }
        ],
        "candidate_invite_email": "Hi Sarah,\n\nWe'd like to invite you to interview...",
        "hiring_manager_brief": "Sarah is strong on Python; probe FastAPI exposure.",
    }


def _stub_hiring_decision() -> dict[str, Any]:
    return {
        "recommendation": "hire",
        "rationale_summary": "Strong on must-haves.",
        "criterion_assessments": [
            {
                "criterion": "Python depth",
                "rating": "above_bar",
                "reasoning": "8 years at scale.",
            }
        ],
        "panel_bias_flags": [],
        "offer_email_draft": "Dear Sarah, we are pleased to offer...",
        "decline_email_draft": "Dear Sarah, after careful consideration...",
    }


def _stub_onboarding() -> dict[str, Any]:
    return {
        "welcome_email": "Welcome aboard!",
        "buddy_match": {"name": "Alex", "role": "Senior Engineer", "rationale": "Same stack."},
        "plan_30": {
            "title": "First 30",
            "objectives": ["Ramp on stack"],
            "activities": ["Pair on PRs"],
            "success_metrics": ["First PR merged"],
        },
        "plan_60": {"title": "60", "objectives": [], "activities": [], "success_metrics": []},
        "plan_90": {"title": "90", "objectives": [], "activities": [], "success_metrics": []},
        "day_one_schedule": [
            {"time_block": "09:00", "activity": "Welcome + laptop setup", "owner": "IT"}
        ],
    }


@pytest.fixture
def llm(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    """Replace llm_adapter callables with deterministic stubs.

    Returns the dict so individual tests can mutate it (e.g. simulate failures).
    """
    state: dict[str, Any] = {
        "jd_output": _stub_jd_output(),
        "candidate_output": _stub_candidate(),
        "bias_output": _stub_bias_review(),
        "interview_kit_output": _stub_interview_kit(),
        "hiring_decision_output": _stub_hiring_decision(),
        "onboarding_output": _stub_onboarding(),
        "screening_failures": set(),  # candidate_ids that should fail
    }

    def fake_optimise(_rough_jd: str) -> dict[str, Any]:
        return state["jd_output"]

    def fake_screen(_jd, _scorecard, cv: str) -> dict[str, Any]:
        if cv in state["screening_failures"]:
            raise RuntimeError("Simulated screening failure")
        return state["candidate_output"]

    def fake_bias(_scorecard, _assessments) -> dict[str, Any]:
        return state["bias_output"]

    def fake_kit(_jd, _scorecard, _cv, _assessment) -> dict[str, Any]:
        return state["interview_kit_output"]

    def fake_decision(_jd, _scorecard, _cv, _assessment, _notes) -> dict[str, Any]:
        return state["hiring_decision_output"]

    def fake_onboarding(_jd, _scorecard, _cv, _assessment, _decision, _start, _roster) -> dict[str, Any]:
        return state["onboarding_output"]

    def fake_roster() -> str:
        return "## Sydney team\n- Alex (Senior Engineer)"

    monkeypatch.setattr(llm_adapter, "optimise_jd", fake_optimise)
    monkeypatch.setattr(llm_adapter, "screen_candidate", fake_screen)
    monkeypatch.setattr(llm_adapter, "review_shortlist_bias", fake_bias)
    monkeypatch.setattr(llm_adapter, "generate_interview_kit", fake_kit)
    monkeypatch.setattr(llm_adapter, "synthesise_decision", fake_decision)
    monkeypatch.setattr(llm_adapter, "build_onboarding_plan", fake_onboarding)
    monkeypatch.setattr(llm_adapter, "load_team_roster", fake_roster)
    return state
