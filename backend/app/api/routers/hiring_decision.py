"""Hiring decision router."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from ...core.auth import Actor, require_writer
from ...schemas.common import ErrorResponse
from ...schemas.hiring_decision import (
    HiringDecisionSynthesizeRequest,
    HiringDecisionSynthesizeResponse,
)
from ...services.orchestrators import hiring_decision as orchestrator
from ..deps import SessionDep

router = APIRouter(prefix="/hiring-decision", tags=["hiring-decision"])


@router.post(
    "/synthesize",
    response_model=HiringDecisionSynthesizeResponse,
    responses={404: {"model": ErrorResponse}, 502: {"model": ErrorResponse}},
    summary="Synthesize a hiring decision recommendation from panel notes + prior artifacts.",
)
def synthesize_decision(
    payload: HiringDecisionSynthesizeRequest,
    session: SessionDep,
    actor: Annotated[Actor, Depends(require_writer)],
) -> HiringDecisionSynthesizeResponse:
    return orchestrator.run(
        session, request=payload, actor_id=actor.actor_id, actor_role=actor.actor_role
    )
