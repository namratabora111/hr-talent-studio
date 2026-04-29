"""Interview kit schemas."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from .common import Confidence, EvidenceRef, PromptVersionRef


class InterviewQuestion(BaseModel):
    question_id: str
    competency: str
    question: str
    follow_ups: list[str] = Field(default_factory=list)
    rubric_levels: list[str] = Field(
        default_factory=list,
        description="Ordered descriptors (e.g. ['below_bar', 'at_bar', 'above_bar']).",
    )


class InterviewKit(BaseModel):
    behavioural_questions: list[InterviewQuestion]
    technical_questions: list[InterviewQuestion]
    candidate_invite_email: str
    hiring_manager_brief: str
    confidence: Confidence
    evidence: list[EvidenceRef] = Field(default_factory=list)


class InterviewKitGenerateRequest(BaseModel):
    workflow_id: str
    candidate_id: str
    kit_focus: list[str] | None = Field(
        None,
        description="Optional emphasis tags, e.g. ['stakeholder-management', 'systems-design'].",
    )
    regenerate_question_id: str | None = Field(
        None, description="If set, regenerate just this question while preserving the rest."
    )
    instruction: str | None = Field(None, description="Free-text recruiter instruction.")
    mode: Literal["full", "regenerate_one"] = "full"


class InterviewKitGenerateResponse(BaseModel):
    workflow_id: str
    output_id: str
    version: int
    output: InterviewKit
    prompt_version: PromptVersionRef
