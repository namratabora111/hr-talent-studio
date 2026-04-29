"""Screening orchestrator: queue an async job, return job acceptance envelope."""

from __future__ import annotations

from sqlalchemy.orm import Session

from ...core.errors import WorkflowNotFoundError
from ...jobs import screening_runner
from ...repositories import screening_repo, workflow_repo
from ...schemas.common import Stage, StageStatus
from ...schemas.screening import (
    ScreeningJobAcceptedResponse,
    ScreeningJobStatus,
    ScreeningRunRequest,
)


def accept(
    session: Session,
    *,
    request: ScreeningRunRequest,
    actor_id: str,
    actor_role: str,
) -> ScreeningJobAcceptedResponse:
    wf = workflow_repo.get_workflow(session, request.workflow_id)
    if wf is None:
        raise WorkflowNotFoundError(request.workflow_id)

    job = screening_repo.create_job(
        session,
        workflow_id=request.workflow_id,
        candidates_total=len(request.candidates),
        request_payload={
            "jd_markdown": request.jd_markdown,
            "scorecard": request.scorecard.model_dump(mode="json")
            if request.scorecard
            else None,
            "candidates": [c.model_dump(mode="json") for c in request.candidates],
        },
    )
    wf.open_screening_job_id = job.id
    workflow_repo.update_stage_status(
        session,
        workflow_id=wf.id,
        stage=Stage.SCREENING,
        status=StageStatus.RUNNING,
    )
    workflow_repo.write_audit_event(
        session,
        workflow_id=wf.id,
        stage=Stage.SCREENING,
        summary=f"Screening job {job.id} accepted ({len(request.candidates)} candidates).",
        actor_id=actor_id,
        actor_role=actor_role,
        after_snapshot={"job_id": job.id, "candidates_total": len(request.candidates)},
    )
    session.commit()  # Make job visible before background thread starts.

    screening_runner.schedule(job.id)

    return ScreeningJobAcceptedResponse(
        job_id=job.id,
        workflow_id=wf.id,
        status=ScreeningJobStatus.QUEUED,
        accepted_at=job.accepted_at,
        candidates_total=len(request.candidates),
    )
