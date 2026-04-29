"""JD optimizer request/response models."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from .common import Confidence, EvidenceRef, PromptVersionRef


class ScorecardItem(BaseModel):
    label: str
    weight: float = Field(..., ge=0.0, le=1.0)
    rationale: str | None = None


class Scorecard(BaseModel):
    must_have: list[ScorecardItem] = Field(default_factory=list)
    nice_to_have: list[ScorecardItem] = Field(default_factory=list)


class BiasFlag(BaseModel):
    severity: Literal["info", "warn", "block"]
    message: str
    excerpt: str | None = None


class JdOptimizeRequest(BaseModel):
    workflow_id: str | None = Field(
        None,
        description="If provided, attach output to this workflow. If omitted, a new workflow is created.",
    )
    role_title: str | None = None
    rough_jd: str = Field(..., min_length=20)


class JdOptimizeOutput(BaseModel):
    polished_jd_markdown: str
    summary_of_changes: list[str] = Field(default_factory=list)
    bias_flags: list[BiasFlag] = Field(default_factory=list)
    scorecard: Scorecard
    confidence: Confidence
    evidence: list[EvidenceRef] = Field(default_factory=list)


class JdOptimizeResponse(BaseModel):
    workflow_id: str
    output_id: str
    version: int
    output: JdOptimizeOutput
    prompt_version: PromptVersionRef
