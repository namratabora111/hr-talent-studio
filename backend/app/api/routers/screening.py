"""Resume screening router (async job pattern)."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from ...schemas.common import ErrorResponse
from ...schemas.screening import (
    ScreeningJobAcceptedResponse,
    ScreeningJobStatusResponse,
    ScreeningRunRequest,
)
from ..deps import ActorDep

router = APIRouter(prefix="/screening", tags=["screening"])


@router.post(
    "/run",
    response_model=ScreeningJobAcceptedResponse,
    status_code=status.HTTP_202_ACCEPTED,
    responses={404: {"model": ErrorResponse}},
    summary="Queue a multi-candidate screening job. Returns job_id for polling.",
)
def run_screening(payload: ScreeningRunRequest, actor: ActorDep) -> ScreeningJobAcceptedResponse:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Screening job runner not yet wired — contract is stable.",
    )


@router.get(
    "/{job_id}",
    response_model=ScreeningJobStatusResponse,
    responses={404: {"model": ErrorResponse}},
    summary="Poll the status (and final result) of a screening job.",
)
def get_screening_status(job_id: str, actor: ActorDep) -> ScreeningJobStatusResponse:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Screening status not yet wired — contract is stable.",
    )
