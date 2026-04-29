"""Copilot natural-language instruction router."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from ...schemas.common import ErrorResponse
from ...schemas.copilot import CopilotMessageRequest, CopilotMessageResponse
from ..deps import ActorDep

router = APIRouter(prefix="/workflows", tags=["copilot"])


@router.post(
    "/{workflow_id}/copilot/messages",
    response_model=CopilotMessageResponse,
    responses={404: {"model": ErrorResponse}, 502: {"model": ErrorResponse}},
    summary="Send a natural-language instruction to the copilot for a stage.",
)
def post_copilot_message(
    workflow_id: str, payload: CopilotMessageRequest, actor: ActorDep
) -> CopilotMessageResponse:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Copilot handler not yet wired — contract is stable.",
    )
