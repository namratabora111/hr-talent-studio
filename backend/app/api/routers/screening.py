"""Resume screening router (async job pattern)."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status

from ...core.auth import Actor, require_writer
from ...schemas.common import ErrorResponse
from ...schemas.screening import (
    ScreeningJobAcceptedResponse,
    ScreeningJobStatusResponse,
    ScreeningRunRequest,
)
from ...services.orchestrators import screening as screening_orchestrator
from ...services.orchestrators import screening_status
from ..deps import ActorDep, SessionDep

router = APIRouter(prefix="/screening", tags=["screening"])


@router.post(
    "/run",
    response_model=ScreeningJobAcceptedResponse,
    status_code=status.HTTP_202_ACCEPTED,
    responses={404: {"model": ErrorResponse}},
    summary="Queue a multi-candidate screening job. Returns job_id for polling.",
)
def run_screening(
    payload: ScreeningRunRequest,
    session: SessionDep,
    actor: Annotated[Actor, Depends(require_writer)],
) -> ScreeningJobAcceptedResponse:
    return screening_orchestrator.accept(
        session, request=payload, actor_id=actor.actor_id, actor_role=actor.actor_role
    )


@router.get(
    "/{job_id}",
    response_model=ScreeningJobStatusResponse,
    responses={404: {"model": ErrorResponse}},
    summary="Poll the status (and final result) of a screening job.",
)
def get_screening_status(
    job_id: str, session: SessionDep, actor: ActorDep
) -> ScreeningJobStatusResponse:
    return screening_status.get(session, job_id)
