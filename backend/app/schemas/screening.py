"""Resume screening request/response models, including async job polling."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field

from .common import Confidence, EvidenceRef, PromptVersionRef
from .jd import Scorecard


class CandidateInput(BaseModel):
    candidate_id: str = Field(..., description="Stable identifier — keep PII out of this field.")
    display_name: str
    cv_text: str = Field(..., min_length=20)


class ScreeningRunRequest(BaseModel):
    workflow_id: str
    jd_markdown: str = Field(..., min_length=20)
    scorecard: Scorecard | None = None
    candidates: list[CandidateInput] = Field(..., min_length=1)


class ScreeningJobStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIAL = "partial"


class CandidateAssessment(BaseModel):
    candidate_id: str
    candidate_name: str
    overall_fit_score: float = Field(..., ge=0.0, le=1.0)
    recommendation: Literal["advance", "hold", "decline"]
    one_line_summary: str
    strengths: list[str] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)
    risks_or_context: list[dict] = Field(default_factory=list)
    confidence: Confidence
    evidence: list[EvidenceRef] = Field(default_factory=list)


class ShortlistBiasReview(BaseModel):
    summary: str
    fairness_flags: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)


class CandidateError(BaseModel):
    candidate_id: str
    error_code: str
    message: str


class ScreeningJobResult(BaseModel):
    assessments: list[CandidateAssessment] = Field(default_factory=list)
    bias_review: ShortlistBiasReview | None = None
    errors: list[CandidateError] = Field(default_factory=list)


class ScreeningJobAcceptedResponse(BaseModel):
    job_id: str
    workflow_id: str
    status: ScreeningJobStatus
    accepted_at: datetime
    candidates_total: int


class ScreeningJobStatusResponse(BaseModel):
    job_id: str
    workflow_id: str
    status: ScreeningJobStatus
    candidates_total: int
    candidates_completed: int
    started_at: datetime | None = None
    finished_at: datetime | None = None
    result: ScreeningJobResult | None = None
    prompt_version: PromptVersionRef | None = None
