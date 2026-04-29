"""Build CSV + PDF exports from approved workflow artifacts."""

from __future__ import annotations

import csv
import io
import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.pdf_export import markdown_to_pdf_bytes  # type: ignore[import-not-found]

from ..core.errors import DomainError, WorkflowNotFoundError
from ..models.db import StageOutput
from ..repositories import workflow_repo


def _approved_output(session: Session, workflow_id: str, stage: str) -> StageOutput | None:
    row = workflow_repo.get_stage_state(session, workflow_id, _stage_enum(stage))
    if row is None or row.current_output_id is None:
        return None
    return session.get(StageOutput, row.current_output_id)


def _stage_enum(stage: str):
    from ..schemas.common import Stage

    return Stage(stage)


def shortlist_csv(session: Session, workflow_id: str) -> bytes:
    wf = workflow_repo.get_workflow(session, workflow_id)
    if wf is None:
        raise WorkflowNotFoundError(workflow_id)
    out = _approved_output(session, workflow_id, "screening")
    if out is None:
        raise DomainError(
            f"Screening output not available for workflow {workflow_id}.",
            code="export_not_ready",
        )

    assessments = out.payload.get("assessments") or []
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "candidate_id",
            "candidate_name",
            "recommendation",
            "overall_fit_score",
            "one_line_summary",
            "strengths",
            "gaps",
            "confidence_score",
            "confidence_level",
        ]
    )
    for a in assessments:
        conf = a.get("confidence") or {}
        writer.writerow(
            [
                a.get("candidate_id", ""),
                a.get("candidate_name", ""),
                a.get("recommendation", ""),
                a.get("overall_fit_score", ""),
                a.get("one_line_summary", ""),
                " | ".join(a.get("strengths") or []),
                " | ".join(a.get("gaps") or []),
                conf.get("score", ""),
                conf.get("level", ""),
            ]
        )
    return buf.getvalue().encode("utf-8")


def report_pdf(session: Session, workflow_id: str) -> bytes:
    wf = workflow_repo.get_workflow(session, workflow_id)
    if wf is None:
        raise WorkflowNotFoundError(workflow_id)

    sections: list[str] = [f"# EatClub Talent Studio — Workflow Report", ""]
    sections.append(f"**Workflow ID:** {workflow_id}")
    if wf.role_title:
        sections.append(f"**Role:** {wf.role_title}")
    sections.append("")

    jd = _approved_output(session, workflow_id, "jd_optimize")
    if jd is not None:
        sections.append("## JD Optimisation")
        sections.append(jd.payload.get("polished_jd_markdown", ""))
        sections.append("")

    screening = _approved_output(session, workflow_id, "screening")
    if screening is not None:
        sections.append("## Shortlist")
        for a in screening.payload.get("assessments", []):
            sections.append(
                f"### {a.get('candidate_name')} — {a.get('recommendation')}"
            )
            sections.append(a.get("one_line_summary", ""))
            sections.append("")

    decision = _approved_output(session, workflow_id, "hiring_decision")
    if decision is not None:
        sections.append("## Hiring Decision")
        sections.append(f"**Recommendation:** {decision.payload.get('recommendation')}")
        sections.append("")
        sections.append(decision.payload.get("rationale_summary", ""))
        sections.append("")

    onboarding = _approved_output(session, workflow_id, "onboarding")
    if onboarding is not None:
        sections.append("## Onboarding")
        sections.append("```")
        sections.append(json.dumps(onboarding.payload, indent=2))
        sections.append("```")

    return markdown_to_pdf_bytes("\n".join(sections), title="Workflow Report")
