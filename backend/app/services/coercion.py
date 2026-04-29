"""Adapt prototype model outputs (free-form dicts) to typed API schemas.

The prototype prompts in `prompts/*.md` predate the typed contract. Rather than
churn prompts on Day 1, we coerce here. Each function is best-effort: missing
fields fall back to safe defaults, unrecognised keys are ignored. Follow-up:
tighten prompts so coercion becomes a no-op.
"""

from __future__ import annotations

from typing import Any

from ..core.errors import ModelOutputError
from ..schemas.common import Confidence, ConfidenceLevel
from ..schemas.hiring_decision import (
    CriterionAssessment,
    HiringDecisionOutput,
    PanelBiasFlag,
)
from ..schemas.interview_kit import InterviewKit, InterviewQuestion
from ..schemas.jd import BiasFlag, JdOptimizeOutput, Scorecard, ScorecardItem
from ..schemas.onboarding import (
    BuddyMatch,
    DayOneItem,
    MilestoneBlock,
    OnboardingPlan,
)
from ..schemas.screening import CandidateAssessment, ShortlistBiasReview

_DEFAULT_CONFIDENCE = Confidence(score=0.6, level=ConfidenceLevel.MEDIUM, rationale=None)


def _confidence_from(payload: dict[str, Any]) -> Confidence:
    raw = payload.get("confidence")
    if isinstance(raw, dict):
        try:
            return Confidence.model_validate(raw)
        except Exception:  # noqa: BLE001
            pass
    if isinstance(raw, (int, float)):
        score = max(0.0, min(1.0, float(raw)))
        return Confidence(score=score, level=_level_for(score))
    if isinstance(raw, str):
        level_map = {"low": 0.3, "medium": 0.6, "high": 0.85}
        score = level_map.get(raw.lower(), 0.6)
        return Confidence(score=score, level=_level_for(score), rationale=None)
    return _DEFAULT_CONFIDENCE


def _level_for(score: float) -> ConfidenceLevel:
    if score >= 0.75:
        return ConfidenceLevel.HIGH
    if score >= 0.5:
        return ConfidenceLevel.MEDIUM
    return ConfidenceLevel.LOW


def _summary_to_list(raw: Any) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, list):
        return [str(x) for x in raw if x]
    return [s.strip() for s in str(raw).split("\n") if s.strip()]


def _scorecard_items(raw: Any) -> list[ScorecardItem]:
    if not isinstance(raw, list):
        return []
    out: list[ScorecardItem] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        label = item.get("criterion") or item.get("label") or "Unnamed criterion"
        rationale_parts = [
            item.get("why_it_matters") or item.get("rationale"),
            item.get("evidence_signal"),
        ]
        rationale = " | ".join(p for p in rationale_parts if p)
        weight = item.get("weight")
        if not isinstance(weight, (int, float)):
            weight = 1.0
        weight = max(0.0, min(1.0, float(weight)))
        out.append(ScorecardItem(label=label, weight=weight, rationale=rationale or None))
    return out


def _bias_flags(raw: Any) -> list[BiasFlag]:
    if not isinstance(raw, list):
        return []
    out: list[BiasFlag] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        message_parts = [item.get("issue"), item.get("rewrite")]
        message = " — ".join(p for p in message_parts if p)
        if not message:
            message = item.get("message") or item.get("category") or "Bias flag"
        severity = item.get("severity")
        if severity not in ("info", "warn", "block"):
            severity = "warn"
        out.append(
            BiasFlag(
                severity=severity,
                message=message,
                excerpt=item.get("original_phrase") or item.get("excerpt"),
            )
        )
    return out


def coerce_jd_output(payload: dict[str, Any]) -> JdOptimizeOutput:
    if "polished_jd_markdown" not in payload:
        raise ModelOutputError("JD optimiser output missing 'polished_jd_markdown'.")
    scorecard_raw = payload.get("scorecard") or {}
    if not isinstance(scorecard_raw, dict):
        scorecard_raw = {}
    return JdOptimizeOutput(
        polished_jd_markdown=str(payload["polished_jd_markdown"]),
        summary_of_changes=_summary_to_list(payload.get("summary_of_changes")),
        bias_flags=_bias_flags(payload.get("bias_flags")),
        scorecard=Scorecard(
            must_have=_scorecard_items(
                scorecard_raw.get("must_have") or scorecard_raw.get("must_haves")
            ),
            nice_to_have=_scorecard_items(
                scorecard_raw.get("nice_to_have") or scorecard_raw.get("nice_to_haves")
            ),
        ),
        confidence=_confidence_from(payload),
        evidence=[],
    )


def coerce_candidate_assessment(
    payload: dict[str, Any], *, candidate_id: str, candidate_name: str
) -> CandidateAssessment:
    rec = payload.get("recommendation")
    if rec not in ("advance", "hold", "decline"):
        rec = "hold"
    score = payload.get("overall_fit_score")
    if not isinstance(score, (int, float)):
        score = 0.5
    score = max(0.0, min(1.0, float(score)))

    return CandidateAssessment(
        candidate_id=candidate_id,
        candidate_name=str(payload.get("candidate_name") or candidate_name),
        overall_fit_score=score,
        recommendation=rec,
        one_line_summary=str(payload.get("one_line_summary") or ""),
        strengths=[str(s) for s in (payload.get("strengths") or []) if s],
        gaps=[str(g) for g in (payload.get("gaps") or []) if g],
        risks_or_context=[
            r for r in (payload.get("risks_or_context") or []) if isinstance(r, dict)
        ],
        confidence=_confidence_from(payload),
        evidence=[],
    )


def coerce_bias_review(payload: dict[str, Any]) -> ShortlistBiasReview:
    return ShortlistBiasReview(
        summary=str(payload.get("summary") or payload.get("overall_summary") or ""),
        fairness_flags=[
            str(f) for f in (payload.get("fairness_flags") or payload.get("flags") or []) if f
        ],
        recommendations=[str(r) for r in (payload.get("recommendations") or []) if r],
    )


def coerce_interview_kit(payload: dict[str, Any]) -> InterviewKit:
    behavioural = _coerce_questions(
        payload.get("behavioural_questions") or payload.get("behavioral_questions")
    )
    technical = _coerce_questions(payload.get("technical_questions"))
    return InterviewKit(
        behavioural_questions=behavioural,
        technical_questions=technical,
        candidate_invite_email=str(
            payload.get("candidate_invite_email") or payload.get("candidate_email") or ""
        ),
        hiring_manager_brief=str(
            payload.get("hiring_manager_brief") or payload.get("manager_brief") or ""
        ),
        confidence=_confidence_from(payload),
        evidence=[],
    )


def _coerce_questions(raw: Any) -> list[InterviewQuestion]:
    if not isinstance(raw, list):
        return []
    out: list[InterviewQuestion] = []
    for i, item in enumerate(raw):
        if not isinstance(item, dict):
            continue
        out.append(
            InterviewQuestion(
                question_id=str(item.get("question_id") or item.get("id") or f"q{i + 1}"),
                competency=str(item.get("competency") or item.get("topic") or "general"),
                question=str(item.get("question") or ""),
                follow_ups=[str(f) for f in (item.get("follow_ups") or []) if f],
                rubric_levels=[str(r) for r in (item.get("rubric_levels") or []) if r],
            )
        )
    return out


def coerce_hiring_decision(payload: dict[str, Any]) -> HiringDecisionOutput:
    rec = payload.get("recommendation")
    if rec not in ("hire", "hire_with_conditions", "no_hire"):
        rec = "no_hire"
    return HiringDecisionOutput(
        recommendation=rec,
        rationale_summary=str(
            payload.get("rationale_summary") or payload.get("summary") or ""
        ),
        criterion_assessments=_coerce_criterion_assessments(
            payload.get("criterion_assessments") or payload.get("criteria") or []
        ),
        panel_bias_flags=_coerce_panel_bias(payload.get("panel_bias_flags") or []),
        offer_email_draft=payload.get("offer_email_draft") or payload.get("offer_email"),
        decline_email_draft=payload.get("decline_email_draft") or payload.get("decline_email"),
        confidence=_confidence_from(payload),
    )


def _coerce_criterion_assessments(raw: Any) -> list[CriterionAssessment]:
    if not isinstance(raw, list):
        return []
    out: list[CriterionAssessment] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        rating = item.get("rating")
        if rating not in ("below_bar", "at_bar", "above_bar"):
            rating = "at_bar"
        out.append(
            CriterionAssessment(
                criterion=str(item.get("criterion") or "criterion"),
                rating=rating,
                reasoning=str(item.get("reasoning") or ""),
                evidence=[],
            )
        )
    return out


def _coerce_panel_bias(raw: Any) -> list[PanelBiasFlag]:
    if not isinstance(raw, list):
        return []
    out: list[PanelBiasFlag] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        severity = item.get("severity")
        if severity not in ("info", "warn", "block"):
            severity = "warn"
        out.append(
            PanelBiasFlag(
                severity=severity,
                message=str(item.get("message") or item.get("issue") or "Bias flag"),
                excerpt=item.get("excerpt") or item.get("original_phrase"),
            )
        )
    return out


def coerce_onboarding_plan(payload: dict[str, Any]) -> OnboardingPlan:
    buddy_raw = payload.get("buddy_match") or {}
    if not isinstance(buddy_raw, dict):
        buddy_raw = {}

    return OnboardingPlan(
        welcome_email=str(payload.get("welcome_email") or ""),
        buddy_match=BuddyMatch(
            name=str(buddy_raw.get("name") or "TBD"),
            role=str(buddy_raw.get("role") or "TBD"),
            rationale=str(buddy_raw.get("rationale") or ""),
        ),
        plan_30=_coerce_milestone(payload.get("plan_30") or payload.get("30_day")),
        plan_60=_coerce_milestone(payload.get("plan_60") or payload.get("60_day")),
        plan_90=_coerce_milestone(payload.get("plan_90") or payload.get("90_day")),
        day_one_schedule=_coerce_day_one(payload.get("day_one_schedule") or []),
        confidence=_confidence_from(payload),
    )


def _coerce_milestone(raw: Any) -> MilestoneBlock:
    if not isinstance(raw, dict):
        raw = {}
    return MilestoneBlock(
        title=str(raw.get("title") or ""),
        objectives=[str(o) for o in (raw.get("objectives") or []) if o],
        activities=[str(a) for a in (raw.get("activities") or []) if a],
        success_metrics=[str(m) for m in (raw.get("success_metrics") or []) if m],
    )


def _coerce_day_one(raw: Any) -> list[DayOneItem]:
    if not isinstance(raw, list):
        return []
    out: list[DayOneItem] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        out.append(
            DayOneItem(
                time_block=str(item.get("time_block") or item.get("time") or ""),
                activity=str(item.get("activity") or ""),
                owner=item.get("owner"),
            )
        )
    return out
