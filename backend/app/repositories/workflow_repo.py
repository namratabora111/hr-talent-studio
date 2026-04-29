"""Workflow / stage / output / action data access."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models.db import (
    AuditEvent,
    HumanAction,
    StageOutput,
    StageStateRow,
    WorkflowRun,
)
from ..schemas.common import Stage, StageStatus

ALL_STAGES: tuple[Stage, ...] = (
    Stage.JD_OPTIMIZE,
    Stage.SCREENING,
    Stage.INTERVIEW_KIT,
    Stage.HIRING_DECISION,
    Stage.ONBOARDING,
)


def _new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:16]}"


def create_workflow(
    session: Session,
    *,
    role_title: str | None = None,
    requisition_id: str | None = None,
    candidate_id: str | None = None,
) -> WorkflowRun:
    wf = WorkflowRun(
        id=_new_id("wf"),
        role_title=role_title,
        requisition_id=requisition_id,
        candidate_id=candidate_id,
    )
    session.add(wf)
    session.flush()
    for stage in ALL_STAGES:
        session.add(
            StageStateRow(
                workflow_id=wf.id,
                stage=stage.value,
                status=StageStatus.PENDING.value,
            )
        )
    session.flush()
    return wf


def get_workflow(session: Session, workflow_id: str) -> WorkflowRun | None:
    return session.get(WorkflowRun, workflow_id)


def list_workflows(
    session: Session, *, page: int, page_size: int
) -> tuple[list[WorkflowRun], int]:
    total = session.execute(select(func.count(WorkflowRun.id))).scalar_one()
    rows = list(
        session.execute(
            select(WorkflowRun)
            .order_by(WorkflowRun.created_at.desc(), WorkflowRun.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).scalars()
    )
    return rows, int(total)


def list_stage_states(session: Session, workflow_id: str) -> list[StageStateRow]:
    rows = session.execute(
        select(StageStateRow).where(StageStateRow.workflow_id == workflow_id)
    ).scalars().all()
    order = {s.value: i for i, s in enumerate(ALL_STAGES)}
    return sorted(rows, key=lambda r: order.get(r.stage, 99))


def get_stage_state(session: Session, workflow_id: str, stage: Stage) -> StageStateRow | None:
    return session.execute(
        select(StageStateRow).where(
            StageStateRow.workflow_id == workflow_id, StageStateRow.stage == stage.value
        )
    ).scalar_one_or_none()


def write_stage_output(
    session: Session,
    *,
    workflow_id: str,
    stage: Stage,
    payload: dict[str, Any],
    prompt_version_id: str | None,
    actor_id: str | None,
) -> StageOutput:
    last_version = session.execute(
        select(StageOutput.version)
        .where(StageOutput.workflow_id == workflow_id, StageOutput.stage == stage.value)
        .order_by(StageOutput.version.desc())
    ).first()
    next_version = (last_version[0] if last_version else 0) + 1

    output = StageOutput(
        id=_new_id("so"),
        workflow_id=workflow_id,
        stage=stage.value,
        version=next_version,
        payload=payload,
        prompt_version_id=prompt_version_id,
        created_by_actor_id=actor_id,
    )
    session.add(output)
    session.flush()
    return output


def get_stage_output(session: Session, output_id: str) -> StageOutput | None:
    return session.get(StageOutput, output_id)


def update_stage_status(
    session: Session,
    *,
    workflow_id: str,
    stage: Stage,
    status: StageStatus,
    current_output_id: str | None = None,
    touch_action: bool = False,
) -> StageStateRow:
    row = get_stage_state(session, workflow_id, stage)
    assert row is not None, f"Stage row missing for {workflow_id}/{stage.value}"
    row.status = status.value
    if current_output_id is not None:
        row.current_output_id = current_output_id
    if touch_action:
        row.last_action_at = datetime.now(timezone.utc)
    wf = session.get(WorkflowRun, workflow_id)
    if wf is not None:
        wf.updated_at = datetime.now(timezone.utc)
    session.flush()
    return row


def find_human_action_by_idempotency(
    session: Session, *, workflow_id: str, idempotency_key: str
) -> HumanAction | None:
    return session.execute(
        select(HumanAction).where(
            HumanAction.workflow_id == workflow_id,
            HumanAction.idempotency_key == idempotency_key,
        )
    ).scalar_one_or_none()


def write_human_action(
    session: Session,
    *,
    workflow_id: str,
    stage: Stage,
    action_type: str,
    actor_id: str,
    actor_role: str,
    target_output_id: str | None,
    reason: str | None,
    instruction: str | None,
    edited_payload: dict[str, Any] | None,
    idempotency_key: str | None,
) -> HumanAction:
    action = HumanAction(
        id=_new_id("ha"),
        workflow_id=workflow_id,
        stage=stage.value,
        action_type=action_type,
        actor_id=actor_id,
        actor_role=actor_role,
        target_output_id=target_output_id,
        reason=reason,
        instruction=instruction,
        edited_payload=edited_payload,
        idempotency_key=idempotency_key,
    )
    session.add(action)
    session.flush()
    return action


def write_audit_event(
    session: Session,
    *,
    workflow_id: str,
    stage: Stage,
    summary: str,
    action_type: str | None = None,
    actor_id: str | None = None,
    actor_role: str | None = None,
    reason: str | None = None,
    before_snapshot: dict[str, Any] | None = None,
    after_snapshot: dict[str, Any] | None = None,
    prompt_version_id: str | None = None,
) -> AuditEvent:
    event = AuditEvent(
        id=_new_id("evt"),
        workflow_id=workflow_id,
        stage=stage.value,
        action_type=action_type,
        actor_id=actor_id,
        actor_role=actor_role,
        summary=summary,
        reason=reason,
        before_snapshot=before_snapshot,
        after_snapshot=after_snapshot,
        prompt_version_id=prompt_version_id,
    )
    session.add(event)
    session.flush()
    return event


def list_audit_events(session: Session, workflow_id: str) -> list[AuditEvent]:
    return list(
        session.execute(
            select(AuditEvent)
            .where(AuditEvent.workflow_id == workflow_id)
            .order_by(AuditEvent.created_at.asc(), AuditEvent.id.asc())
        ).scalars()
    )
