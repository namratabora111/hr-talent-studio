"""JD optimizer router."""

from __future__ import annotations

from fastapi import APIRouter

from ...core.auth import Actor, require_writer
from ...schemas.common import ErrorResponse
from ...schemas.jd import JdOptimizeRequest, JdOptimizeResponse
from ...services.orchestrators import jd as jd_orchestrator
from ..deps import SessionDep
from typing import Annotated
from fastapi import Depends

router = APIRouter(prefix="/jd", tags=["jd"])


@router.post(
    "/optimize",
    response_model=JdOptimizeResponse,
    responses={
        404: {"model": ErrorResponse},
        502: {"model": ErrorResponse, "description": "Model produced invalid output."},
    },
    summary="Optimize a rough JD draft and surface bias flags + scorecard.",
)
def optimize_jd(
    payload: JdOptimizeRequest,
    session: SessionDep,
    actor: Annotated[Actor, Depends(require_writer)],
) -> JdOptimizeResponse:
    return jd_orchestrator.run(
        session, request=payload, actor_id=actor.actor_id, actor_role=actor.actor_role
    )
