"""HITL action handler — applies approve/edit/reject/regenerate/override to a stage."""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from ..core.errors import (
    ReasonRequiredError,
    StageNotReadyError,
    WorkflowNotFoundError,
)
from ..repositories import workflow_repo
from ..schemas.common import (
    ActionType,
    ActorRef,
    ActorRole,
    PromptVersionRef,
    Stage,
    StageOutputRef,
    StageStatus,
)
from ..schemas.workflow import (
    StageState,
    TimelineEntry,
    WorkflowActionRequest,
    WorkflowActionResponse,
)
from .timeline import _to_entry  # type: ignore[import-not-found]
from .workflow_state import _stage_state_dto


# Status from which each action is allowed. None means "any".
_ALLOWED_STATES: dict[ActionType, set[StageStatus] | None] = {
    ActionType.APPROVE: {StageStatus.AWAITING_DECISION},
    ActionType.EDIT: {StageStatus.AWAITING_DECISION, StageStatus.APPROVED},
    ActionType.REJECT: {StageStatus.AWAITING_DECISION},
    ActionType.REGENERATE: {StageStatus.AWAITING_DECISION, StageStatus.REJECTED},
    ActionType.OVERRIDE: {StageStatus.AWAITING_DECISION, StageStatus.APPROVED},
}


def _resolve_target_output_id(
    session: Session, *, workflow_id: str, stage: Stage, requested: str | None
) -> str | None:
    if requested:
        return requested
    row = workflow_repo.get_stage_state(session, workflow_id, stage)
    return row.current_output_id if row else None


def apply_action(
    session: Session,
    *,
    workflow_id: str,
    request: WorkflowActionRequest,
    actor_id: str,
    actor_role: str,
) -> WorkflowActionResponse:
    wf = workflow_repo.get_workflow(session, workflow_id)
    if wf is None:
        raise WorkflowNotFoundError(workflow_id)

    if request.idempotency_key:
        prior = workflow_repo.find_human_action_by_idempotency(
            session, workflow_id=workflow_id, idempotency_key=request.idempotency_key
        )
        if prior is not None:
            return _replay_response(session, workflow_id=workflow_id, prior=prior)

    stage_row = workflow_repo.get_stage_state(session, workflow_id, request.stage)
    if stage_row is None:
        raise StageNotReadyError(request.stage.value, "missing")
    current_status = StageStatus(stage_row.status)

    allowed = _ALLOWED_STATES.get(request.action)
    if allowed is not None and current_status not in allowed:
        raise StageNotReadyError(request.stage.value, current_status.value)

    if request.action in (ActionType.REJECT, ActionType.OVERRIDE):
        if not (request.reason and request.reason.strip()):
            raise ReasonRequiredError(request.action.value)

    target_output_id = _resolve_target_output_id(
        session,
        workflow_id=workflow_id,
        stage=request.stage,
        requested=request.target_output_id,
    )

    before_snapshot = (
        {"stage_output_id": target_output_id, "status": current_status.value}
        if target_output_id
        else {"status": current_status.value}
    )

    new_status = _next_status(request.action)
    new_current_output_id: str | None = target_output_id
    after_snapshot: dict[str, Any] = {"status": new_status.value}

    if request.action == ActionType.EDIT:
        if request.edited_payload is None:
            raise ReasonRequiredError("edit")  # reuse 422; missing payload is a contract error
        new_output = workflow_repo.write_stage_output(
            session,
            workflow_id=workflow_id,
            stage=request.stage,
            payload=request.edited_payload,
            prompt_version_id=None,
            actor_id=actor_id,
        )
        new_current_output_id = new_output.id
        after_snapshot.update(
            {"stage_output_id": new_output.id, "version": new_output.version, "edited_by_human": True}
        )

    workflow_repo.update_stage_status(
        session,
        workflow_id=workflow_id,
        stage=request.stage,
        status=new_status,
        current_output_id=new_current_output_id,
        touch_action=True,
    )

    human_action = workflow_repo.write_human_action(
        session,
        workflow_id=workflow_id,
        stage=request.stage,
        action_type=request.action.value,
        actor_id=actor_id,
        actor_role=actor_role,
        target_output_id=new_current_output_id,
        reason=request.reason,
        instruction=request.instruction,
        edited_payload=request.edited_payload,
        idempotency_key=request.idempotency_key,
    )
    audit = workflow_repo.write_audit_event(
        session,
        workflow_id=workflow_id,
        stage=request.stage,
        summary=_summary(request.action, request.stage, current_status, new_status),
        action_type=request.action.value,
        actor_id=actor_id,
        actor_role=actor_role,
        reason=request.reason,
        before_snapshot=before_snapshot,
        after_snapshot=after_snapshot,
    )

    new_state_row = workflow_repo.get_stage_state(session, workflow_id, request.stage)
    assert new_state_row is not None

    return WorkflowActionResponse(
        workflow_id=workflow_id,
        event=_to_entry(session, audit),
        new_state=_stage_state_dto(new_state_row),
    )


def _next_status(action: ActionType) -> StageStatus:
    if action == ActionType.APPROVE:
        return StageStatus.APPROVED
    if action == ActionType.EDIT:
        return StageStatus.APPROVED
    if action == ActionType.REJECT:
        return StageStatus.REJECTED
    if action == ActionType.REGENERATE:
        return StageStatus.REGENERATING
    if action == ActionType.OVERRIDE:
        return StageStatus.APPROVED
    raise StageNotReadyError("unknown", action.value)


def _summary(
    action: ActionType, stage: Stage, prev: StageStatus, nxt: StageStatus
) -> str:
    return f"Human {action.value} on {stage.value}: {prev.value} → {nxt.value}"


def _replay_response(
    session: Session, *, workflow_id: str, prior: Any
) -> WorkflowActionResponse:
    """Rebuild the response we returned when this idempotency key was first used."""
    from sqlalchemy import select

    from ..models.db import AuditEvent

    audit = session.execute(
        select(AuditEvent)
        .where(
            AuditEvent.workflow_id == workflow_id,
            AuditEvent.action_type == prior.action_type,
            AuditEvent.actor_id == prior.actor_id,
            AuditEvent.created_at >= prior.created_at,
        )
        .order_by(AuditEvent.created_at.asc())
        .limit(1)
    ).scalar_one_or_none()

    stage_row = workflow_repo.get_stage_state(session, workflow_id, Stage(prior.stage))
    assert stage_row is not None and audit is not None
    return WorkflowActionResponse(
        workflow_id=workflow_id,
        event=_to_entry(session, audit),
        new_state=_stage_state_dto(stage_row),
    )
