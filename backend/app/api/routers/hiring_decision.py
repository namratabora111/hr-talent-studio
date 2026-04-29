"""Hiring decision router."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from ...schemas.common import ErrorResponse
from ...schemas.hiring_decision import (
    HiringDecisionSynthesizeRequest,
    HiringDecisionSynthesizeResponse,
)
from ..deps import ActorDep

router = APIRouter(prefix="/hiring-decision", tags=["hiring-decision"])


@router.post(
    "/synthesize",
    response_model=HiringDecisionSynthesizeResponse,
    responses={404: {"model": ErrorResponse}, 502: {"model": ErrorResponse}},
    summary="Synthesize a hiring decision recommendation from panel notes + prior artifacts.",
)
def synthesize_decision(
    payload: HiringDecisionSynthesizeRequest, actor: ActorDep
) -> HiringDecisionSynthesizeResponse:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Hiring decision orchestrator not yet wired — contract is stable.",
    )
