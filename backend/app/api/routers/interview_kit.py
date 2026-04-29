"""Interview kit router."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from ...core.auth import Actor, require_writer
from ...schemas.common import ErrorResponse
from ...schemas.interview_kit import (
    InterviewKitGenerateRequest,
    InterviewKitGenerateResponse,
)
from ...services.orchestrators import interview_kit as orchestrator
from ..deps import SessionDep

router = APIRouter(prefix="/interview-kit", tags=["interview-kit"])


@router.post(
    "/generate",
    response_model=InterviewKitGenerateResponse,
    responses={404: {"model": ErrorResponse}, 502: {"model": ErrorResponse}},
    summary="Generate or regenerate an interview kit (questions, rubric, emails).",
)
def generate_interview_kit(
    payload: InterviewKitGenerateRequest,
    session: SessionDep,
    actor: Annotated[Actor, Depends(require_writer)],
) -> InterviewKitGenerateResponse:
    return orchestrator.run(
        session, request=payload, actor_id=actor.actor_id, actor_role=actor.actor_role
    )
