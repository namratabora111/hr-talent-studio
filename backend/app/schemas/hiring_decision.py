"""Hiring decision schemas."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from .common import Confidence, EvidenceRef, PromptVersionRef

DecisionRecommendation = Literal["hire", "hire_with_conditions", "no_hire"]


class CriterionAssessment(BaseModel):
    criterion: str
    rating: Literal["below_bar", "at_bar", "above_bar"]
    reasoning: str
    evidence: list[EvidenceRef] = Field(default_factory=list)


class PanelBiasFlag(BaseModel):
    severity: Literal["info", "warn", "block"]
    message: str
    excerpt: str | None = None


class HiringDecisionOutput(BaseModel):
    recommendation: DecisionRecommendation
    rationale_summary: str
    criterion_assessments: list[CriterionAssessment]
    panel_bias_flags: list[PanelBiasFlag] = Field(default_factory=list)
    offer_email_draft: str | None = None
    decline_email_draft: str | None = None
    confidence: Confidence


class HiringDecisionSynthesizeRequest(BaseModel):
    workflow_id: str
    candidate_id: str
    panel_notes: str = Field(..., min_length=10)


class HiringDecisionSynthesizeResponse(BaseModel):
    workflow_id: str
    output_id: str
    version: int
    output: HiringDecisionOutput
    prompt_version: PromptVersionRef
