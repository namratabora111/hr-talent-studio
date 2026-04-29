"""Hiring decision orchestrator."""

from __future__ import annotations

from sqlalchemy.orm import Session

from ...core.errors import WorkflowNotFoundError
from ...repositories import prompt_repo, workflow_repo
from ...schemas.common import PromptVersionRef, Stage, StageStatus
from ...schemas.hiring_decision import (
    HiringDecisionSynthesizeRequest,
    HiringDecisionSynthesizeResponse,
)
from .. import coercion, llm_adapter
from . import _stage_inputs


def run(
    session: Session,
    *,
    request: HiringDecisionSynthesizeRequest,
    actor_id: str,
    actor_role: str,
) -> HiringDecisionSynthesizeResponse:
    wf = workflow_repo.get_workflow(session, request.workflow_id)
    if wf is None:
        raise WorkflowNotFoundError(request.workflow_id)

    jd_md, scorecard, cv_text, assessment = _stage_inputs.collect_for_hiring_decision(
        session, request.workflow_id, request.candidate_id
    )
    raw = llm_adapter.synthesise_decision(
        jd_md, scorecard, cv_text, assessment, request.panel_notes
    )
    output = coercion.coerce_hiring_decision(raw)

    pv = prompt_repo.register_from_file(
        session, name="hiring_decision", file_name="hiring_decision.md"
    )
    stage_output = workflow_repo.write_stage_output(
        session,
        workflow_id=wf.id,
        stage=Stage.HIRING_DECISION,
        payload=output.model_dump(mode="json"),
        prompt_version_id=pv.id,
        actor_id=actor_id,
    )
    workflow_repo.update_stage_status(
        session,
        workflow_id=wf.id,
        stage=Stage.HIRING_DECISION,
        status=StageStatus.AWAITING_DECISION,
        current_output_id=stage_output.id,
    )
    workflow_repo.write_audit_event(
        session,
        workflow_id=wf.id,
        stage=Stage.HIRING_DECISION,
        summary=f"AI synthesised hiring decision v{stage_output.version}",
        actor_id=actor_id,
        actor_role=actor_role,
        after_snapshot={"stage_output_id": stage_output.id, "version": stage_output.version},
        prompt_version_id=pv.id,
    )
    return HiringDecisionSynthesizeResponse(
        workflow_id=wf.id,
        output_id=stage_output.id,
        version=stage_output.version,
        output=output,
        prompt_version=PromptVersionRef(name=pv.name, version=pv.version, sha256=pv.sha256),
    )
