"""Interview kit router."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from ...schemas.common import ErrorResponse
from ...schemas.interview_kit import (
    InterviewKitGenerateRequest,
    InterviewKitGenerateResponse,
)
from ..deps import ActorDep

router = APIRouter(prefix="/interview-kit", tags=["interview-kit"])


@router.post(
    "/generate",
    response_model=InterviewKitGenerateResponse,
    responses={404: {"model": ErrorResponse}, 502: {"model": ErrorResponse}},
    summary="Generate or regenerate an interview kit (questions, rubric, emails).",
)
def generate_interview_kit(
    payload: InterviewKitGenerateRequest, actor: ActorDep
) -> InterviewKitGenerateResponse:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Interview kit orchestrator not yet wired — contract is stable.",
    )
