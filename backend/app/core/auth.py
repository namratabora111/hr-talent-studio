"""Authentication stub.

MVP uses request-scoped actor headers (`X-Actor-Id`, `X-Actor-Role`). Phase-2 should
replace this with proper SSO/IAM-backed auth — keep the `Actor` shape stable.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status

ALLOWED_ROLES = frozenset({"recruiter", "hiring_manager", "admin", "auditor"})
WRITE_ROLES = frozenset({"recruiter", "hiring_manager", "admin"})


@dataclass(frozen=True)
class Actor:
    actor_id: str
    actor_role: str

    def can_write(self) -> bool:
        return self.actor_role in WRITE_ROLES


def _resolve_actor(
    x_actor_id: Annotated[str | None, Header(alias="X-Actor-Id")] = None,
    x_actor_role: Annotated[str | None, Header(alias="X-Actor-Role")] = None,
) -> Actor:
    actor_id = (x_actor_id or "").strip() or "demo-recruiter"
    actor_role = (x_actor_role or "recruiter").strip().lower()
    if actor_role not in ALLOWED_ROLES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Unknown actor role: {actor_role}",
        )
    return Actor(actor_id=actor_id, actor_role=actor_role)


def require_actor() -> Actor:
    return Depends(_resolve_actor)


def require_writer(actor: Annotated[Actor, Depends(_resolve_actor)]) -> Actor:
    if not actor.can_write():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Actor role lacks write permission for this action.",
        )
    return actor
