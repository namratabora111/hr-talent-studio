"""Onboarding plan orchestrator."""

from __future__ import annotations

from sqlalchemy.orm import Session

from ...core.errors import WorkflowNotFoundError
from ...repositories import prompt_repo, workflow_repo
from ...schemas.common import PromptVersionRef, Stage, StageStatus
from ...schemas.onboarding import (
    OnboardingGenerateRequest,
    OnboardingGenerateResponse,
)
from .. import coercion, llm_adapter
from . import _stage_inputs


def run(
    session: Session,
    *,
    request: OnboardingGenerateRequest,
    actor_id: str,
    actor_role: str,
) -> OnboardingGenerateResponse:
    wf = workflow_repo.get_workflow(session, request.workflow_id)
    if wf is None:
        raise WorkflowNotFoundError(request.workflow_id)

    jd_md, scorecard, cv_text, assessment, decision = _stage_inputs.collect_for_onboarding(
        session, request.workflow_id, request.candidate_id
    )
    roster = request.team_roster_markdown or llm_adapter.load_team_roster()
    raw = llm_adapter.build_onboarding_plan(
        jd_md, scorecard, cv_text, assessment, decision, str(request.start_date), roster
    )
    output = coercion.coerce_onboarding_plan(raw)

    pv = prompt_repo.register_from_file(
        session, name="onboarding_plan", file_name="onboarding_plan.md"
    )
    stage_output = workflow_repo.write_stage_output(
        session,
        workflow_id=wf.id,
        stage=Stage.ONBOARDING,
        payload=output.model_dump(mode="json"),
        prompt_version_id=pv.id,
        actor_id=actor_id,
    )
    workflow_repo.update_stage_status(
        session,
        workflow_id=wf.id,
        stage=Stage.ONBOARDING,
        status=StageStatus.AWAITING_DECISION,
        current_output_id=stage_output.id,
    )
    workflow_repo.write_audit_event(
        session,
        workflow_id=wf.id,
        stage=Stage.ONBOARDING,
        summary=f"AI generated onboarding plan v{stage_output.version}",
        actor_id=actor_id,
        actor_role=actor_role,
        after_snapshot={"stage_output_id": stage_output.id, "version": stage_output.version},
        prompt_version_id=pv.id,
    )
    return OnboardingGenerateResponse(
        workflow_id=wf.id,
        output_id=stage_output.id,
        version=stage_output.version,
        output=output,
        prompt_version=PromptVersionRef(name=pv.name, version=pv.version, sha256=pv.sha256),
    )
