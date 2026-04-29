"""Workflow state, action, and timeline schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, model_validator

from .common import (
    ActionType,
    ActorRef,
    PromptVersionRef,
    Stage,
    StageOutputRef,
    StageStatus,
)


class StageState(BaseModel):
    stage: Stage
    status: StageStatus
    current_output: StageOutputRef | None = None
    last_action_at: datetime | None = None
    pending_required_actions: list[str] = Field(default_factory=list)


class WorkflowSummary(BaseModel):
    workflow_id: str
    role_title: str | None = None
    requisition_id: str | None = None
    candidate_id: str | None = None
    created_at: datetime
    updated_at: datetime


class WorkflowCreateRequest(BaseModel):
    role_title: str | None = None
    requisition_id: str | None = None
    candidate_id: str | None = None


class WorkflowListResponse(BaseModel):
    items: list[WorkflowSummary]
    total: int
    page: int = Field(..., ge=1)
    page_size: int = Field(..., ge=1, le=100)


class WorkflowState(BaseModel):
    workflow: WorkflowSummary
    stages: list[StageState]
    open_screening_job_id: str | None = None


class WorkflowActionRequest(BaseModel):
    stage: Stage
    action: ActionType
    target_output_id: str | None = Field(
        None,
        description="Specific stage output the action targets. Defaults to current output.",
    )
    reason: str | None = Field(
        None,
        description="Required for `reject` and `override`. Strongly recommended for `edit` of high-impact items.",
    )
    edited_payload: dict[str, Any] | None = Field(
        None,
        description="For action=edit, the new artifact payload (validated against stage schema by the server).",
    )
    instruction: str | None = Field(
        None, description="For action=regenerate, optional natural-language instruction."
    )
    idempotency_key: str | None = Field(
        None,
        description="Client-supplied key. Replaying the same key returns the original event without mutating state.",
    )

    @model_validator(mode="after")
    def _enforce_reason(self) -> "WorkflowActionRequest":
        if self.action in (ActionType.REJECT, ActionType.OVERRIDE):
            if not (self.reason and self.reason.strip()):
                raise ValueError(f"Action '{self.action.value}' requires a non-empty reason.")
        return self


class TimelineEntry(BaseModel):
    event_id: str
    workflow_id: str
    stage: Stage
    action_type: ActionType | None = None
    actor: ActorRef | None = Field(
        None, description="Null for AI-originated events (e.g. stage output produced).",
    )
    summary: str
    reason: str | None = None
    before_snapshot: dict[str, Any] | None = None
    after_snapshot: dict[str, Any] | None = None
    prompt_version: PromptVersionRef | None = None
    created_at: datetime


class WorkflowActionResponse(BaseModel):
    workflow_id: str
    event: TimelineEntry
    new_state: StageState


class WorkflowTimelineResponse(BaseModel):
    workflow_id: str
    events: list[TimelineEntry]
