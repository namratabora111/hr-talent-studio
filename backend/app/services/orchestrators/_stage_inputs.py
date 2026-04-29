"""Helpers to assemble cross-stage inputs from prior persisted outputs.

Stages 3/4/5 reuse JD + scorecard + screening assessment data; rather than
threading every parameter through the API surface, we re-hydrate from prior
stage outputs when callers supply only `workflow_id` + `candidate_id`.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from ...core.errors import DomainError, StageNotReadyError
from ...models.db import StageOutput, StageStateRow


def _latest_output(session: Session, workflow_id: str, stage: str) -> StageOutput | None:
    return session.execute(
        select(StageOutput)
        .where(StageOutput.workflow_id == workflow_id, StageOutput.stage == stage)
        .order_by(StageOutput.version.desc())
        .limit(1)
    ).scalar_one_or_none()


def _approved_jd(session: Session, workflow_id: str) -> dict[str, Any]:
    row = session.execute(
        select(StageStateRow).where(
            StageStateRow.workflow_id == workflow_id, StageStateRow.stage == "jd_optimize"
        )
    ).scalar_one_or_none()
    if row is None or row.current_output_id is None:
        raise StageNotReadyError("jd_optimize", row.status if row else "missing")
    output = session.get(StageOutput, row.current_output_id)
    if output is None:
        raise StageNotReadyError("jd_optimize", "missing_output")
    return output.payload


def _candidate_assessment(
    session: Session, workflow_id: str, candidate_id: str
) -> tuple[dict[str, Any], str]:
    """Returns (assessment_dict, candidate_cv_text). cv_text is best-effort."""
    out = _latest_output(session, workflow_id, "screening")
    if out is None:
        raise StageNotReadyError("screening", "no_output_yet")
    assessments = out.payload.get("assessments") or []
    match = next((a for a in assessments if a.get("candidate_id") == candidate_id), None)
    if match is None:
        raise DomainError(
            f"No screening assessment for candidate {candidate_id} in workflow {workflow_id}.",
            code="candidate_not_screened",
        )
    cv_text = out.payload.get("_cv_text_by_candidate", {}).get(candidate_id, "")
    return match, cv_text


def _approved_decision(session: Session, workflow_id: str) -> dict[str, Any] | None:
    out = _latest_output(session, workflow_id, "hiring_decision")
    if out is None:
        return None
    return out.payload


def collect_for_interview_kit(
    session: Session, workflow_id: str, candidate_id: str
) -> tuple[str, dict | None, str, dict]:
    jd_payload = _approved_jd(session, workflow_id)
    jd_md = jd_payload.get("polished_jd_markdown") or ""
    scorecard = jd_payload.get("scorecard")
    assessment, cv = _candidate_assessment(session, workflow_id, candidate_id)
    return jd_md, scorecard, cv, assessment


def collect_for_hiring_decision(
    session: Session, workflow_id: str, candidate_id: str
) -> tuple[str, dict | None, str, dict]:
    return collect_for_interview_kit(session, workflow_id, candidate_id)


def collect_for_onboarding(
    session: Session, workflow_id: str, candidate_id: str
) -> tuple[str, dict | None, str, dict, dict | None]:
    jd_md, scorecard, cv, assessment = collect_for_interview_kit(
        session, workflow_id, candidate_id
    )
    decision = _approved_decision(session, workflow_id)
    return jd_md, scorecard, cv, assessment, decision
