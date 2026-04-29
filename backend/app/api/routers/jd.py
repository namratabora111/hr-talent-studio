"""JD optimizer router. Bodies are stubbed pending orchestrator wiring."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from ...schemas.common import ErrorResponse
from ...schemas.jd import JdOptimizeRequest, JdOptimizeResponse
from ..deps import ActorDep

router = APIRouter(prefix="/jd", tags=["jd"])


@router.post(
    "/optimize",
    response_model=JdOptimizeResponse,
    responses={
        502: {"model": ErrorResponse, "description": "Model produced invalid output."},
    },
    summary="Optimize a rough JD draft and surface bias flags + scorecard.",
)
def optimize_jd(payload: JdOptimizeRequest, actor: ActorDep) -> JdOptimizeResponse:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="JD optimize orchestrator not yet wired — contract is stable.",
    )
