"""In-process screening job runner.

MVP uses FastAPI BackgroundTasks (single-process). Phase-2 should swap this for
a real queue (RQ/Celery/arq) without changing the public job_id contract.

Per-candidate failures are isolated: one bad candidate doesn't fail the job.
The job ends in status `completed` (all OK), `partial` (some failed), or
`failed` (all failed).
"""

from __future__ import annotations

import threading
from typing import Any

from sqlalchemy.orm import Session

from ..core.logging import get_logger
from ..models.db import get_session
from ..repositories import prompt_repo, screening_repo, workflow_repo
from ..schemas.common import Stage, StageStatus
from ..schemas.screening import CandidateError
from ..services import coercion, llm_adapter

log = get_logger("jobs.screening")


def _run_candidate(
    jd: str, scorecard: dict | None, candidate: dict[str, Any]
) -> tuple[dict | None, CandidateError | None]:
    candidate_id = candidate["candidate_id"]
    try:
        raw = llm_adapter.screen_candidate(jd, scorecard, candidate["cv_text"])
        assessment = coercion.coerce_candidate_assessment(
            raw, candidate_id=candidate_id, candidate_name=candidate["display_name"]
        )
        return assessment.model_dump(mode="json"), None
    except Exception as exc:  # noqa: BLE001
        log.warning("candidate %s screening failed: %s", candidate_id, exc)
        return None, CandidateError(
            candidate_id=candidate_id,
            error_code="screening_failed",
            message=str(exc),
        )


def _execute(job_id: str) -> None:
    """Body of the background task — owns its own session."""
    session: Session = get_session()
    try:
        job = screening_repo.get_job(session, job_id)
        if job is None:
            log.error("screening job %s vanished before execution", job_id)
            return
        screening_repo.mark_running(session, job)
        session.commit()

        request = job.request_payload
        jd: str = request["jd_markdown"]
        scorecard: dict | None = request.get("scorecard")
        candidates: list[dict] = request["candidates"]

        assessments: list[dict] = []
        errors: list[CandidateError] = []
        for i, c in enumerate(candidates):
            ok, err = _run_candidate(jd, scorecard, c)
            if ok is not None:
                assessments.append(ok)
            if err is not None:
                errors.append(err)
            screening_repo.update_progress(session, job, completed=i + 1)
            session.commit()

        bias = None
        if assessments:
            try:
                raw_bias = llm_adapter.review_shortlist_bias(scorecard, assessments)
                bias = coercion.coerce_bias_review(raw_bias).model_dump(mode="json")
            except Exception as exc:  # noqa: BLE001
                log.warning("bias review failed: %s", exc)

        # CV text is kept against candidate_id for downstream stages (interview kit etc.).
        cv_lookup = {c["candidate_id"]: c["cv_text"] for c in candidates}

        result_payload = {
            "assessments": assessments,
            "bias_review": bias,
            "errors": [e.model_dump() for e in errors],
            "_cv_text_by_candidate": cv_lookup,
        }

        if not assessments:
            final_status = "failed"
        elif errors:
            final_status = "partial"
        else:
            final_status = "completed"

        screening_repo.finalize(
            session, job, status=final_status, result_payload=result_payload
        )

        pv = prompt_repo.register_from_file(
            session, name="resume_screener", file_name="resume_screener.md"
        )
        stage_output = workflow_repo.write_stage_output(
            session,
            workflow_id=job.workflow_id,
            stage=Stage.SCREENING,
            payload=result_payload,
            prompt_version_id=pv.id,
            actor_id=None,
        )
        next_status = (
            StageStatus.REJECTED if final_status == "failed" else StageStatus.AWAITING_DECISION
        )
        workflow_repo.update_stage_status(
            session,
            workflow_id=job.workflow_id,
            stage=Stage.SCREENING,
            status=next_status,
            current_output_id=stage_output.id,
        )
        workflow_repo.write_audit_event(
            session,
            workflow_id=job.workflow_id,
            stage=Stage.SCREENING,
            summary=(
                f"Screening job {job.id} {final_status} "
                f"({len(assessments)}/{len(candidates)} candidates)."
            ),
            after_snapshot={
                "stage_output_id": stage_output.id,
                "candidates_total": len(candidates),
                "errors": [e.model_dump() for e in errors],
            },
            prompt_version_id=pv.id,
        )
        session.commit()
        log.info("screening job %s finished status=%s", job_id, final_status)
    except Exception:  # noqa: BLE001
        session.rollback()
        log.exception("screening job %s crashed", job_id)
        try:
            job = screening_repo.get_job(session, job_id)
            if job is not None:
                screening_repo.finalize(
                    session, job, status="failed", result_payload={"errors": ["job_crashed"]}
                )
                session.commit()
        except Exception:  # noqa: BLE001
            session.rollback()
    finally:
        session.close()


def schedule(job_id: str) -> None:
    """Run the job in a daemon thread. Background tasks must not block requests."""
    t = threading.Thread(target=_execute, args=(job_id,), daemon=True, name=f"screen-{job_id}")
    t.start()
