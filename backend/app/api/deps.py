"""Shared FastAPI dependencies."""

from __future__ import annotations

from typing import Annotated, Iterator

from fastapi import Depends
from sqlalchemy.orm import Session

from ..core.auth import Actor, _resolve_actor
from ..models.db import get_session

ActorDep = Annotated[Actor, Depends(_resolve_actor)]


def _session_dep() -> Iterator[Session]:
    session = get_session()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


SessionDep = Annotated[Session, Depends(_session_dep)]
