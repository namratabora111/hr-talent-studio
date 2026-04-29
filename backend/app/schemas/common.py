"""Shared schemas: enums, audit envelope, evidence, error envelope."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class Stage(str, Enum):
    JD_OPTIMIZE = "jd_optimize"
    SCREENING = "screening"
    INTERVIEW_KIT = "interview_kit"
    HIRING_DECISION = "hiring_decision"
    ONBOARDING = "onboarding"


class StageStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    AWAITING_DECISION = "awaiting_decision"
    APPROVED = "approved"
    REJECTED = "rejected"
    REGENERATING = "regenerating"
    DONE = "done"


class ActionType(str, Enum):
    APPROVE = "approve"
    EDIT = "edit"
    REJECT = "reject"
    REGENERATE = "regenerate"
    OVERRIDE = "override"


class ActorRole(str, Enum):
    RECRUITER = "recruiter"
    HIRING_MANAGER = "hiring_manager"
    ADMIN = "admin"
    AUDITOR = "auditor"


class ConfidenceLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Confidence(BaseModel):
    score: float = Field(..., ge=0.0, le=1.0, description="Normalised 0..1 confidence score.")
    level: ConfidenceLevel
    rationale: str | None = None


class EvidenceRef(BaseModel):
    """Pointer back to a source snippet that supports an AI claim."""

    source: str = Field(..., description="Source artifact identifier, e.g. 'cv', 'jd', 'panel_notes'.")
    locator: str | None = Field(None, description="Optional locator (heading, line range, snippet id).")
    snippet: str | None = Field(None, description="Verbatim cited snippet — must not contain unredacted PII beyond name.")


class ActorRef(BaseModel):
    actor_id: str
    actor_role: ActorRole


class PromptVersionRef(BaseModel):
    name: str
    version: str = Field(..., description="Hash or semver-like identifier.")
    sha256: str | None = None


class StageOutputRef(BaseModel):
    stage: Stage
    version: int = Field(..., ge=1)
    output_id: str


class ErrorResponse(BaseModel):
    code: str
    message: str
    details: dict[str, Any] | None = None


class TimestampedModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    created_at: datetime
