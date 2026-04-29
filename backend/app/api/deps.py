"""Shared FastAPI dependencies."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends

from ..core.auth import Actor, _resolve_actor

ActorDep = Annotated[Actor, Depends(_resolve_actor)]
