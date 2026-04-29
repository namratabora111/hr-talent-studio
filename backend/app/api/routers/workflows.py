"""Workflow create/list/state/action/timeline router."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from ...core.auth import Actor, require_writer
from ...repositories import workflow_repo
from ...schemas.common import ErrorResponse
from ...schemas.workflow import (
    WorkflowActionRequest,
    WorkflowActionResponse,
    WorkflowCreateRequest,
    WorkflowListResponse,
    WorkflowState,
    WorkflowSummary,
    WorkflowTimelineResponse,
)
from ...services import timeline as timeline_service
from ...services import workflow_actions, workflow_state
from ..deps import ActorDep, SessionDep

router = APIRouter(prefix="/workflows", tags=["workflows"])


def _to_summary(wf) -> WorkflowSummary:
    return WorkflowSummary(
        workflow_id=wf.id,
        role_title=wf.role_title,
        requisition_id=wf.requisition_id,
        candidate_id=wf.candidate_id,
        created_at=wf.created_at,
        updated_at=wf.updated_at,
    )


@router.post(
    "",
    response_model=WorkflowSummary,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new workflow explicitly (decoupled from JD optimize).",
)
def create_workflow(
    payload: WorkflowCreateRequest,
    session: SessionDep,
    actor: Annotated[Actor, Depends(require_writer)],
) -> WorkflowSummary:
    wf = workflow_repo.create_workflow(
        session,
        role_title=payload.role_title,
        requisition_id=payload.requisition_id,
        candidate_id=payload.candidate_id,
    )
    workflow_repo.write_audit_event(
        session,
        workflow_id=wf.id,
        stage=workflow_repo.ALL_STAGES[0],
        summary=f"Workflow {wf.id} created (role={wf.role_title or 'unspecified'}).",
        action_type=None,
        actor_id=actor.actor_id,
        actor_role=actor.actor_role,
        after_snapshot={"workflow_id": wf.id, "role_title": wf.role_title},
    )
    return _to_summary(wf)


@router.get(
    "",
    response_model=WorkflowListResponse,
    summary="List workflows (paginated).",
)
def list_workflows(
    session: SessionDep,
    actor: ActorDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> WorkflowListResponse:
    rows, total = workflow_repo.list_workflows(
        session, page=page, page_size=page_size
    )
    return WorkflowListResponse(
        items=[_to_summary(r) for r in rows],
        total=total,
        page=page,
        page_size=page_size,
    )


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
