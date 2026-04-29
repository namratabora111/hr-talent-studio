"""Copilot natural-language handler.

MVP: keyword-based intent inference + a structured response surfacing the user's
instruction. High-impact intents (regenerate, edit of approved state) flag
`requires_human_confirmation=True` so the UI must show an explicit confirm step
before applying. Phase-2 should swap the rule-based inference for a model call.
"""

from __future__ import annotations

import re
import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from ..core.errors import WorkflowNotFoundError
from ..repositories import workflow_repo
from ..schemas.common import (
    Confidence,
    ConfidenceLevel,
    Stage,
    StageStatus,
)
from ..schemas.copilot import (
    CopilotIntent,
    CopilotMessageRequest,
    CopilotMessageResponse,
    ProposedPatch,
)


_INTENT_RULES: list[tuple[CopilotIntent, re.Pattern[str]]] = [
    (CopilotIntent.ASK_WHY, re.compile(r"\b(why|explain|reason|because)\b", re.I)),
    (CopilotIntent.EXPLAIN_RANK, re.compile(r"\b(rank|above|below|over|compare)\b", re.I)),
    (CopilotIntent.REGENERATE, re.compile(r"\b(regenerate|redo|try again|rerun)\b", re.I)),
    (CopilotIntent.EDIT, re.compile(r"\b(rewrite|tighten|tone down|shorten|expand|edit|change)\b", re.I)),
]


def _infer_intent(instruction: str) -> CopilotIntent:
    for intent, pattern in _INTENT_RULES:
        if pattern.search(instruction):
            return intent
    return CopilotIntent.UNKNOWN


def _proposed_patch(
    intent: CopilotIntent, target_output_id: str | None, target_item_ref: str | None
) -> ProposedPatch | None:
    if target_output_id is None:
        return None
    if intent == CopilotIntent.REGENERATE:
        if target_item_ref:
            return ProposedPatch(
                target_output_id=target_output_id,
                patch_kind="regenerate_section",
                field_path=target_item_ref,
            )
        return ProposedPatch(
            target_output_id=target_output_id, patch_kind="regenerate_full"
        )
    if intent == CopilotIntent.EDIT:
        return ProposedPatch(
            target_output_id=target_output_id,
            patch_kind="replace_field",
            field_path=target_item_ref,
        )
    return None


def handle_message(
    session: Session,
    *,
    workflow_id: str,
    request: CopilotMessageRequest,
    actor_id: str,
    actor_role: str,
) -> CopilotMessageResponse:
    wf = workflow_repo.get_workflow(session, workflow_id)
    if wf is None:
        raise WorkflowNotFoundError(workflow_id)

    intent = _infer_intent(request.instruction)
    patch = _proposed_patch(intent, request.target_output_id, request.target_item_ref)

    stage_row = workflow_repo.get_stage_state(session, workflow_id, request.stage)
    current_status = StageStatus(stage_row.status) if stage_row else StageStatus.PENDING

    requires_confirm = bool(
        patch is not None
        and (
            patch.patch_kind in ("regenerate_full", "regenerate_section")
            or current_status == StageStatus.APPROVED
        )
    )

    if intent == CopilotIntent.ASK_WHY:
        explanation = (
            "Recapping the AI's reasoning for this stage. The recruiter must still "
            "decide — see the evidence panel for cited snippets."
        )
        confidence = Confidence(score=0.7, level=ConfidenceLevel.MEDIUM, rationale="Heuristic match")
    elif intent == CopilotIntent.EXPLAIN_RANK:
        explanation = (
            "The screening output ranks candidates by overall fit score; relative "
            "ordering reflects must-have coverage and gaps. See per-candidate "
            "strengths/gaps for detail."
        )
        confidence = Confidence(score=0.65, level=ConfidenceLevel.MEDIUM, rationale="Heuristic match")
    elif intent == CopilotIntent.REGENERATE:
        explanation = (
            "Will regenerate the requested item with your instruction applied. "
            "This will produce a new version once you confirm."
        )
        confidence = Confidence(score=0.8, level=ConfidenceLevel.HIGH, rationale="High-impact action")
    elif intent == CopilotIntent.EDIT:
        explanation = "Proposing a targeted edit. Review the proposed patch and confirm to apply."
        confidence = Confidence(score=0.7, level=ConfidenceLevel.MEDIUM, rationale="Edit intent")
    else:
        explanation = (
            "I couldn't classify this instruction confidently. Please rephrase, "
            "or use one of the quick actions (Accept / Edit / Reject / Regenerate / Ask Why)."
        )
        confidence = Confidence(score=0.3, level=ConfidenceLevel.LOW, rationale="Intent unknown")

    workflow_repo.write_audit_event(
        session,
        workflow_id=workflow_id,
        stage=request.stage,
        summary=f"Copilot message ({intent.value}): {request.instruction[:140]}",
        action_type=None,
        actor_id=actor_id,
        actor_role=actor_role,
        after_snapshot={
            "intent": intent.value,
            "target_output_id": request.target_output_id,
            "target_item_ref": request.target_item_ref,
            "requires_human_confirmation": requires_confirm,
        },
    )

    return CopilotMessageResponse(
        message_id=f"msg_{uuid.uuid4().hex[:16]}",
        stage=request.stage,
        intent=intent,
        explanation=explanation,
        proposed_patch=patch,
        confidence=confidence,
        evidence=[],
        requires_human_confirmation=requires_confirm,
        created_at=datetime.now(timezone.utc),
    )
