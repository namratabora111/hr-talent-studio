"""Onboarding plan router."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from ...schemas.common import ErrorResponse
from ...schemas.onboarding import (
    OnboardingGenerateRequest,
    OnboardingGenerateResponse,
)
from ..deps import ActorDep

router = APIRouter(prefix="/onboarding", tags=["onboarding"])


@router.post(
    "/generate",
    response_model=OnboardingGenerateResponse,
    responses={404: {"model": ErrorResponse}, 502: {"model": ErrorResponse}},
    summary="Generate a personalised 30/60/90 onboarding plan + welcome email.",
)
def generate_onboarding(
    payload: OnboardingGenerateRequest, actor: ActorDep
) -> OnboardingGenerateResponse:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Onboarding orchestrator not yet wired — contract is stable.",
    )
