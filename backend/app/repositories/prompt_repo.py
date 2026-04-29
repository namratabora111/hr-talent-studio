"""Prompt version registry — record the exact prompt sha used to produce an artifact."""

from __future__ import annotations

import hashlib
import uuid
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.config import PROJECT_ROOT
from ..models.db import PromptVersion

_PROMPTS_DIR = PROJECT_ROOT / "prompts"


def _hash_prompt_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def register_from_file(session: Session, *, name: str, file_name: str) -> PromptVersion:
    """Register (or fetch) the prompt version row for a bundled prompt file.

    Versions are content-addressed by sha256, so re-running with an unchanged
    prompt returns the same row.
    """
    path = _PROMPTS_DIR / file_name
    text = path.read_text(encoding="utf-8")
    sha = _hash_prompt_text(text)

    existing = session.execute(
        select(PromptVersion).where(PromptVersion.name == name, PromptVersion.sha256 == sha)
    ).scalar_one_or_none()
    if existing is not None:
        return existing

    row = PromptVersion(
        id=f"pv_{uuid.uuid4().hex[:16]}",
        name=name,
        version=sha[:12],
        sha256=sha,
    )
    session.add(row)
    session.flush()
    return row


def get(session: Session, prompt_version_id: str | None) -> PromptVersion | None:
    if prompt_version_id is None:
        return None
    return session.get(PromptVersion, prompt_version_id)
