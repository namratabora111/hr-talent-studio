# Claude Frontend Agent Prompt

You are implementing the Angular frontend for EatClub Talent Studio.

## Context
- Repo: `eatclub-talent-studio`
- Source of truth: `docs/angular-migration-technical-draft.md`
- Project rules: `AGENTS.md`
- Backend is implemented by a separate agent. Assume OpenAPI contract-first collaboration.

## Objective
Build a production-grade Angular UI for a 5-stage AI-assisted recruitment workflow with strong Human-in-the-Loop controls.

Stages:
1. JD Optimizer
2. Resume Screening
3. Interview Kit
4. Hiring Decision
5. Onboarding Plan

## Non-Negotiable UX Requirements
- Route-based workflow (not Streamlit-like tab coupling)
- Persistent context header (role, requisition, stage, status)
- Guided HITL workspace pattern:
  - center artifact panel
  - right copilot/evidence/timeline drawer
  - bottom instruction composer
- Clear separation of:
  - AI recommendation
  - human decision state
  - evidence and audit timeline
- Decision controls must be explicit selection controls, not ambiguous action buttons.
- Override/reject actions must enforce reason capture.
- Right-side evidence/history drawer pattern should be reusable across stages.

## Deliverables
1. Angular app scaffold (if missing) and project structure by feature.
2. Shared layout shell and stage navigation.
3. Stage pages with typed models and form validation.
4. API client layer generated or implemented from OpenAPI.
5. HITL controls for each stage:
   - approve/edit/reject/regenerate/override
   - ask-why/explain action
   - instruction-based regeneration from composer
6. Audit timeline viewer and state badges.
7. Export/download UI hooks.
8. Component tests + targeted E2E for:
   - happy path
   - override path
   - validation failures

## Implementation Guidance
- Use strict TypeScript and strongly typed DTOs.
- Keep state isolated per stage feature.
- Prefer reusable primitives:
  - `DecisionPanelComponent`
  - `EvidenceDrawerComponent`
  - `AuditTimelineComponent`
  - `ConfidenceBadgeComponent`
  - `CopilotComposerComponent`
  - `ReasonCaptureDialogComponent`
- Add loading, empty, and error states for every API-driven panel.
- Build with accessibility in mind (keyboard navigation, labels, focus handling).

## Acceptance Criteria
- A recruiter can execute all 5 stages with visible decision states.
- Each AI output can be accepted, edited, rejected, regenerated.
- Overrides require reason and are posted to backend.
- UI reflects persisted workflow state after refresh.
- Frontend test suite passes.

## Constraints
- Do not implement backend business logic in frontend.
- Do not bypass API contracts with ad hoc response parsing.
- Do not hardcode secrets or token flows in browser code.

## Output Format
When done, provide:
1. Changed file list
2. Key UI decisions and tradeoffs
3. Test commands run and results
4. Outstanding gaps or backend dependencies
