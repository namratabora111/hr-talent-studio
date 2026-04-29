"""Workflow state, action, and timeline router."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from ...schemas.common import ErrorResponse
from ...schemas.workflow import (
    WorkflowActionRequest,
    WorkflowActionResponse,
    WorkflowState,
    WorkflowTimelineResponse,
)
from ..deps import ActorDep

router = APIRouter(prefix="/workflows", tags=["workflows"])


@router.get(
    "/{workflow_id}/state",
    response_model=WorkflowState,
    responses={404: {"model": ErrorResponse}},
    summary="Read full workflow state (per-stage status + current outputs).",
)
def get_workflow_state(workflow_id: str, actor: ActorDep) -> WorkflowState:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Workflow state read not yet wired — contract is stable.",
    )


@router.get(
    "/{workflow_id}/timeline",
    response_model=WorkflowTimelineResponse,
    responses={404: {"model": ErrorResponse}},
    summary="Read the full audit timeline (AI events + human actions) for a workflow.",
)
def get_workflow_timeline(workflow_id: str, actor: ActorDep) -> WorkflowTimelineResponse:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Workflow timeline read not yet wired — contract is stable.",
    )


@router.post(
    "/{workflow_id}/actions",
    response_model=WorkflowActionResponse,
    responses={
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse, "description": "Stage not in a state that accepts this action."},
        422: {"model": ErrorResponse, "description": "Required reason missing for reject/override."},
    },
    summary="Apply a human action (approve/edit/reject/regenerate/override) to a stage output.",
)
def post_workflow_action(
    workflow_id: str, payload: WorkflowActionRequest, actor: ActorDep
) -> WorkflowActionResponse:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Workflow action handler not yet wired — contract is stable.",
    )
