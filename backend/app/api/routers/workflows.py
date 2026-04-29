"""Workflow state, action, and timeline router."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from ...core.auth import Actor, require_writer
from ...schemas.common import ErrorResponse
from ...schemas.workflow import (
    WorkflowActionRequest,
    WorkflowActionResponse,
    WorkflowState,
    WorkflowTimelineResponse,
)
from ...services import timeline as timeline_service
from ...services import workflow_actions, workflow_state
from ..deps import ActorDep, SessionDep

router = APIRouter(prefix="/workflows", tags=["workflows"])


@router.get(
    "/{workflow_id}/state",
    response_model=WorkflowState,
    responses={404: {"model": ErrorResponse}},
    summary="Read full workflow state (per-stage status + current outputs).",
)
def get_workflow_state(
    workflow_id: str, session: SessionDep, actor: ActorDep
) -> WorkflowState:
    return workflow_state.build_workflow_state(session, workflow_id)


@router.get(
    "/{workflow_id}/timeline",
    response_model=WorkflowTimelineResponse,
    responses={404: {"model": ErrorResponse}},
    summary="Read the full audit timeline (AI events + human actions) for a workflow.",
)
def get_workflow_timeline(
    workflow_id: str, session: SessionDep, actor: ActorDep
) -> WorkflowTimelineResponse:
    return timeline_service.get_timeline(session, workflow_id)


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
    workflow_id: str,
    payload: WorkflowActionRequest,
    session: SessionDep,
    actor: Annotated[Actor, Depends(require_writer)],
) -> WorkflowActionResponse:
    return workflow_actions.apply_action(
        session,
        workflow_id=workflow_id,
        request=payload,
        actor_id=actor.actor_id,
        actor_role=actor.actor_role,
    )
