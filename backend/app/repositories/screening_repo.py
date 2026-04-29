"""Screening job persistence."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from ..models.db import ScreeningJob


def _new_id() -> str:
    return f"sj_{uuid.uuid4().hex[:16]}"


def create_job(
    session: Session,
    *,
    workflow_id: str,
    candidates_total: int,
    request_payload: dict[str, Any],
) -> ScreeningJob:
    job = ScreeningJob(
        id=_new_id(),
        workflow_id=workflow_id,
        status="queued",
        candidates_total=candidates_total,
        candidates_completed=0,
        request_payload=request_payload,
    )
    session.add(job)
    session.flush()
    return job


def get_job(session: Session, job_id: str) -> ScreeningJob | None:
    return session.get(ScreeningJob, job_id)


def mark_running(session: Session, job: ScreeningJob) -> None:
    job.status = "running"
    job.started_at = datetime.now(timezone.utc)
    session.flush()


def update_progress(session: Session, job: ScreeningJob, *, completed: int) -> None:
    job.candidates_completed = completed
    session.flush()


def finalize(
    session: Session,
    job: ScreeningJob,
    *,
    status: str,
    result_payload: dict[str, Any],
) -> None:
    job.status = status
    job.result_payload = result_payload
    job.finished_at = datetime.now(timezone.utc)
    session.flush()
