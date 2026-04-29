"""JD optimiser orchestrator: LLM call → persist stage output → audit event."""

from __future__ import annotations

from sqlalchemy.orm import Session

from ...core.errors import WorkflowNotFoundError
from ...core.logging import get_logger
from ...repositories import prompt_repo, workflow_repo
from ...schemas.common import (
    PromptVersionRef,
    Stage,
    StageStatus,
)
from ...schemas.jd import JdOptimizeRequest, JdOptimizeResponse
from .. import coercion, llm_adapter

log = get_logger("orchestrator.jd")


def run(
    session: Session,
    *,
    request: JdOptimizeRequest,
    actor_id: str,
    actor_role: str,
) -> JdOptimizeResponse:
    if request.workflow_id:
        wf = workflow_repo.get_workflow(session, request.workflow_id)
        if wf is None:
            raise WorkflowNotFoundError(request.workflow_id)
    else:
        wf = workflow_repo.create_workflow(session, role_title=request.role_title)

    raw = llm_adapter.optimise_jd(request.rough_jd)
    output = coercion.coerce_jd_output(raw)

    pv = prompt_repo.register_from_file(session, name="jd_optimiser", file_name="jd_optimiser.md")
    stage_output = workflow_repo.write_stage_output(
        session,
        workflow_id=wf.id,
        stage=Stage.JD_OPTIMIZE,
        payload=output.model_dump(mode="json"),
        prompt_version_id=pv.id,
        actor_id=actor_id,
    )
    workflow_repo.update_stage_status(
        session,
        workflow_id=wf.id,
        stage=Stage.JD_OPTIMIZE,
        status=StageStatus.AWAITING_DECISION,
        current_output_id=stage_output.id,
    )
    workflow_repo.write_audit_event(
        session,
        workflow_id=wf.id,
        stage=Stage.JD_OPTIMIZE,
        summary=f"AI generated JD optimisation v{stage_output.version}",
        action_type=None,
        actor_id=actor_id,
        actor_role=actor_role,
        after_snapshot={"stage_output_id": stage_output.id, "version": stage_output.version},
        prompt_version_id=pv.id,
    )

    log.info(
        "jd_optimize workflow=%s output=%s version=%s actor=%s",
        wf.id, stage_output.id, stage_output.version, actor_id,
    )

    return JdOptimizeResponse(
        workflow_id=wf.id,
        output_id=stage_output.id,
        version=stage_output.version,
        output=output,
        prompt_version=PromptVersionRef(name=pv.name, version=pv.version, sha256=pv.sha256),
    )
