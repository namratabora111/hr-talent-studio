"""Read-side: build a ScreeningJobStatusResponse from the persisted job row."""

from __future__ import annotations

from sqlalchemy.orm import Session

from ...core.errors import ScreeningJobNotFoundError
from ...repositories import prompt_repo, screening_repo
from ...schemas.common import PromptVersionRef
from ...schemas.screening import (
    CandidateAssessment,
    CandidateError,
    ScreeningJobResult,
    ScreeningJobStatus,
    ScreeningJobStatusResponse,
    ShortlistBiasReview,
)


def get(session: Session, job_id: str) -> ScreeningJobStatusResponse:
    job = screening_repo.get_job(session, job_id)
    if job is None:
        raise ScreeningJobNotFoundError(job_id)

    result = None
    pv_ref = None
    if job.result_payload:
        assessments = [
            CandidateAssessment.model_validate(a)
            for a in (job.result_payload.get("assessments") or [])
        ]
        bias_raw = job.result_payload.get("bias_review")
        bias = ShortlistBiasReview.model_validate(bias_raw) if bias_raw else None
        errors = [
            CandidateError.model_validate(e)
            for e in (job.result_payload.get("errors") or [])
        ]
        result = ScreeningJobResult(assessments=assessments, bias_review=bias, errors=errors)

        # Look up the prompt version we recorded against the stage output (best-effort).
        from ...models.db import StageOutput  # local import to avoid cycle
        from sqlalchemy import select

        out_row = session.execute(
            select(StageOutput)
            .where(
                StageOutput.workflow_id == job.workflow_id,
                StageOutput.stage == "screening",
            )
            .order_by(StageOutput.version.desc())
            .limit(1)
        ).scalar_one_or_none()
        if out_row is not None and out_row.prompt_version_id:
            pv = prompt_repo.get(session, out_row.prompt_version_id)
            if pv is not None:
                pv_ref = PromptVersionRef(name=pv.name, version=pv.version, sha256=pv.sha256)

    return ScreeningJobStatusResponse(
        job_id=job.id,
        workflow_id=job.workflow_id,
        status=ScreeningJobStatus(job.status),
        candidates_total=job.candidates_total,
        candidates_completed=job.candidates_completed,
        started_at=job.started_at,
        finished_at=job.finished_at,
        result=result,
        prompt_version=pv_ref,
    )
