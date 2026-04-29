"""Helpers for loading the bundled JDs and candidate CVs from disk."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
JDS_DIR = DATA_DIR / "jds"
CANDIDATES_DIR = DATA_DIR / "candidates"


@dataclass(frozen=True)
class Candidate:
    file_name: str
    display_name: str
    cv_text: str


@dataclass(frozen=True)
class JD:
    file_name: str
    display_name: str
    text: str


def _humanise(stem: str) -> str:
    """Convert '03_priya_raman' -> 'Priya Raman'."""
    bare = re.sub(r"^\d+_", "", stem)
    return bare.replace("_", " ").title()


def load_candidates() -> list[Candidate]:
    return [
        Candidate(
            file_name=p.name,
            display_name=_humanise(p.stem),
            cv_text=p.read_text(encoding="utf-8"),
        )
        for p in sorted(CANDIDATES_DIR.glob("*.md"))
    ]


def load_jds() -> list[JD]:
    return [
        JD(
            file_name=p.name,
            display_name=_humanise(p.stem.replace("rough_draft_", "")),
            text=p.read_text(encoding="utf-8"),
        )
        for p in sorted(JDS_DIR.glob("*.md"))
        if not p.stem.startswith("rough_draft_")
    ]
