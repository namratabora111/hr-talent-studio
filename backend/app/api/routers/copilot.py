"""Copilot natural-language instruction router."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from ...core.auth import Actor, require_writer
from ...schemas.common import ErrorResponse
from ...schemas.copilot import CopilotMessageRequest, CopilotMessageResponse
from ...services import copilot as copilot_service
from ..deps import SessionDep

router = APIRouter(prefix="/workflows", tags=["copilot"])


@router.post(
    "/{workflow_id}/copilot/messages",
    response_model=CopilotMessageResponse,
    responses={404: {"model": ErrorResponse}, 502: {"model": ErrorResponse}},
    summary="Send a natural-language instruction to the copilot for a stage.",
)
def post_copilot_message(
    workflow_id: str,
    payload: CopilotMessageRequest,
    session: SessionDep,
    actor: Annotated[Actor, Depends(require_writer)],
) -> CopilotMessageResponse:
    return copilot_service.handle_message(
        session,
        workflow_id=workflow_id,
        request=payload,
        actor_id=actor.actor_id,
        actor_role=actor.actor_role,
    )
