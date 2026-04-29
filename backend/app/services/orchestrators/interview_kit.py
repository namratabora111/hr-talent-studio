"""Interview kit orchestrator."""

from __future__ import annotations

from sqlalchemy.orm import Session

from ...core.errors import WorkflowNotFoundError
from ...repositories import prompt_repo, workflow_repo
from ...schemas.common import PromptVersionRef, Stage, StageStatus
from ...schemas.interview_kit import (
    InterviewKitGenerateRequest,
    InterviewKitGenerateResponse,
)
from .. import coercion, llm_adapter
from . import _stage_inputs


def run(
    session: Session,
    *,
    request: InterviewKitGenerateRequest,
    actor_id: str,
    actor_role: str,
) -> InterviewKitGenerateResponse:
    wf = workflow_repo.get_workflow(session, request.workflow_id)
    if wf is None:
        raise WorkflowNotFoundError(request.workflow_id)

    jd_md, scorecard, cv_text, screening_assessment = _stage_inputs.collect_for_interview_kit(
        session, request.workflow_id, request.candidate_id
    )

    raw = llm_adapter.generate_interview_kit(jd_md, scorecard, cv_text, screening_assessment)
    output = coercion.coerce_interview_kit(raw)

    pv = prompt_repo.register_from_file(session, name="interview_kit", file_name="interview_kit.md")
    stage_output = workflow_repo.write_stage_output(
        session,
        workflow_id=wf.id,
        stage=Stage.INTERVIEW_KIT,
        payload=output.model_dump(mode="json"),
        prompt_version_id=pv.id,
        actor_id=actor_id,
    )
    workflow_repo.update_stage_status(
        session,
        workflow_id=wf.id,
        stage=Stage.INTERVIEW_KIT,
        status=StageStatus.AWAITING_DECISION,
        current_output_id=stage_output.id,
    )
    workflow_repo.write_audit_event(
        session,
        workflow_id=wf.id,
        stage=Stage.INTERVIEW_KIT,
        summary=f"AI generated interview kit v{stage_output.version}",
        actor_id=actor_id,
        actor_role=actor_role,
        after_snapshot={"stage_output_id": stage_output.id, "version": stage_output.version},
        prompt_version_id=pv.id,
    )

    return InterviewKitGenerateResponse(
        workflow_id=wf.id,
        output_id=stage_output.id,
        version=stage_output.version,
        output=output,
        prompt_version=PromptVersionRef(name=pv.name, version=pv.version, sha256=pv.sha256),
    )
