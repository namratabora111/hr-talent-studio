"""Auth-context stub schema.

`GET /api/v1/me` returns this. MVP returns a fixed dev recruiter; when SSO lands
the same shape will be served from a real identity claim.
"""

from __future__ import annotations

from pydantic import BaseModel

from .common import ActorRole


class MeResponse(BaseModel):
    actor_id: str
    actor_role: ActorRole
    display_name: str
