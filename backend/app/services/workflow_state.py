"""Compose workflow state DTOs from persisted rows."""

from __future__ import annotations

from sqlalchemy.orm import Session

from ..core.errors import WorkflowNotFoundError
from ..models.db import StageStateRow, WorkflowRun
from ..repositories import workflow_repo
from ..schemas.common import Stage, StageOutputRef, StageStatus
from ..schemas.workflow import StageState, WorkflowState, WorkflowSummary


def _stage_state_dto(row: StageStateRow, output_stage: Stage | None = None) -> StageState:
    output_ref = None
    if row.current_output_id:
        # We only have output_id + version derivable from caller context; expose minimal ref.
        # The full ref (with version) is enriched by the router via repo lookup if needed.
        output_ref = StageOutputRef(
            stage=Stage(row.stage),
            version=1,
            output_id=row.current_output_id,
        )
    return StageState(
        stage=Stage(row.stage),
        status=StageStatus(row.status),
        current_output=output_ref,
        last_action_at=row.last_action_at,
        pending_required_actions=_pending_actions_for_status(StageStatus(row.status)),
    )


def _pending_actions_for_status(status: StageStatus) -> list[str]:
    if status == StageStatus.AWAITING_DECISION:
        return ["approve_or_edit_or_reject"]
    if status == StageStatus.REJECTED:
        return ["regenerate_with_instruction"]
    return []


def build_workflow_state(session: Session, workflow_id: str) -> WorkflowState:
    wf = workflow_repo.get_workflow(session, workflow_id)
    if wf is None:
        raise WorkflowNotFoundError(workflow_id)
    rows = workflow_repo.list_stage_states(session, workflow_id)
    return WorkflowState(
        workflow=_workflow_summary(wf),
        stages=[_stage_state_dto(r) for r in rows],
        open_screening_job_id=wf.open_screening_job_id,
    )


def _workflow_summary(wf: WorkflowRun) -> WorkflowSummary:
    return WorkflowSummary(
        workflow_id=wf.id,
        role_title=wf.role_title,
        requisition_id=wf.requisition_id,
        candidate_id=wf.candidate_id,
        created_at=wf.created_at,
        updated_at=wf.updated_at,
    )
