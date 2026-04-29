"""Copilot conversation schemas — natural-language instructions per stage."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field

from .common import Confidence, EvidenceRef, Stage


class CopilotIntent(str, Enum):
    ASK_WHY = "ask_why"
    EDIT = "edit"
    REGENERATE = "regenerate"
    EXPLAIN_RANK = "explain_rank"
    UNKNOWN = "unknown"


class CopilotMessageRequest(BaseModel):
    stage: Stage
    instruction: str = Field(..., min_length=1)
    target_output_id: str | None = None
    target_item_ref: str | None = Field(
        None,
        description="Optional pointer to a sub-item (e.g. question_id, candidate_id) the instruction concerns.",
    )


class ProposedPatch(BaseModel):
    target_output_id: str
    patch_kind: Literal["replace_field", "regenerate_section", "regenerate_full"]
    field_path: str | None = None
    proposed_value: Any | None = None


class CopilotMessageResponse(BaseModel):
    message_id: str
    stage: Stage
    intent: CopilotIntent
    explanation: str
    proposed_patch: ProposedPatch | None = None
    confidence: Confidence
    evidence: list[EvidenceRef] = Field(default_factory=list)
    requires_human_confirmation: bool = Field(
        ...,
        description="True when the proposed change would mutate approved/decision-grade state — frontend MUST surface a confirm action before applying.",
    )
    created_at: datetime
