"""Onboarding plan router."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from ...core.auth import Actor, require_writer
from ...schemas.common import ErrorResponse
from ...schemas.onboarding import (
    OnboardingGenerateRequest,
    OnboardingGenerateResponse,
)
from ...services.orchestrators import onboarding as orchestrator
from ..deps import SessionDep

router = APIRouter(prefix="/onboarding", tags=["onboarding"])


@router.post(
    "/generate",
    response_model=OnboardingGenerateResponse,
    responses={404: {"model": ErrorResponse}, 502: {"model": ErrorResponse}},
    summary="Generate a personalised 30/60/90 onboarding plan + welcome email.",
)
def generate_onboarding(
    payload: OnboardingGenerateRequest,
    session: SessionDep,
    actor: Annotated[Actor, Depends(require_writer)],
) -> OnboardingGenerateResponse:
    return orchestrator.run(
        session, request=payload, actor_id=actor.actor_id, actor_role=actor.actor_role
    )
