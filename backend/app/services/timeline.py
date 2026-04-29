"""Build TimelineEntry DTOs from AuditEvent rows."""

from __future__ import annotations

from sqlalchemy.orm import Session

from ..core.errors import WorkflowNotFoundError
from ..models.db import AuditEvent
from ..repositories import prompt_repo, workflow_repo
from ..schemas.common import (
    ActionType,
    ActorRef,
    ActorRole,
    PromptVersionRef,
    Stage,
)
from ..schemas.workflow import TimelineEntry, WorkflowTimelineResponse


def _to_entry(session: Session, evt: AuditEvent) -> TimelineEntry:
    actor = None
    if evt.actor_id and evt.actor_role:
        actor = ActorRef(actor_id=evt.actor_id, actor_role=ActorRole(evt.actor_role))
    pv = prompt_repo.get(session, evt.prompt_version_id)
    pv_ref = (
        PromptVersionRef(name=pv.name, version=pv.version, sha256=pv.sha256) if pv else None
    )
    return TimelineEntry(
        event_id=evt.id,
        workflow_id=evt.workflow_id,
        stage=Stage(evt.stage),
        action_type=ActionType(evt.action_type) if evt.action_type else None,
        actor=actor,
        summary=evt.summary,
        reason=evt.reason,
        before_snapshot=evt.before_snapshot,
        after_snapshot=evt.after_snapshot,
        prompt_version=pv_ref,
        created_at=evt.created_at,
    )


def get_timeline(session: Session, workflow_id: str) -> WorkflowTimelineResponse:
    wf = workflow_repo.get_workflow(session, workflow_id)
    if wf is None:
        raise WorkflowNotFoundError(workflow_id)
    rows = workflow_repo.list_audit_events(session, workflow_id)
    return WorkflowTimelineResponse(
        workflow_id=workflow_id,
        events=[_to_entry(session, r) for r in rows],
    )
