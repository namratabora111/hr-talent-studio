"""Auth-context endpoint.

MVP stub: returns a fixed dev recruiter. The frontend's HTTP interceptor reads
this on startup and uses the values for `X-Actor-Id` / `X-Actor-Role` headers.
"""

from __future__ import annotations

from fastapi import APIRouter

from ...schemas.common import ActorRole
from ...schemas.me import MeResponse

router = APIRouter(tags=["meta"])


@router.get(
    "/me",
    response_model=MeResponse,
    summary="Return the current actor identity (MVP stub).",
)
def get_me() -> MeResponse:
    return MeResponse(
        actor_id="dev-recruiter-1",
        actor_role=ActorRole.RECRUITER,
        display_name="Demo Recruiter",
    )
