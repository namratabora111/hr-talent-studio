"""Onboarding plan schemas."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field

from .common import Confidence, PromptVersionRef


class BuddyMatch(BaseModel):
    name: str
    role: str
    rationale: str


class MilestoneBlock(BaseModel):
    title: str
    objectives: list[str] = Field(default_factory=list)
    activities: list[str] = Field(default_factory=list)
    success_metrics: list[str] = Field(default_factory=list)


class DayOneItem(BaseModel):
    time_block: str
    activity: str
    owner: str | None = None


class OnboardingPlan(BaseModel):
    welcome_email: str
    buddy_match: BuddyMatch
    plan_30: MilestoneBlock
    plan_60: MilestoneBlock
    plan_90: MilestoneBlock
    day_one_schedule: list[DayOneItem]
    confidence: Confidence


class OnboardingGenerateRequest(BaseModel):
    workflow_id: str
    candidate_id: str
    start_date: date
    team_roster_markdown: str | None = Field(
        None,
        description="Optional override for the team roster context. Defaults to the bundled roster.",
    )


class OnboardingGenerateResponse(BaseModel):
    workflow_id: str
    output_id: str
    version: int
    output: OnboardingPlan
    prompt_version: PromptVersionRef
