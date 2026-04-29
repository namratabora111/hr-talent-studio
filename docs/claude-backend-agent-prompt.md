# Claude Backend Agent Prompt

You are implementing the FastAPI backend for EatClub Talent Studio.

## Context
- Repo: `eatclub-talent-studio`
- Source of truth: `docs/angular-migration-technical-draft.md`
- Project rules: `AGENTS.md`
- Frontend is implemented by a separate agent. Maintain strict API contracts.

## Objective
Wrap existing Python domain logic (`app/*.py`) with a production-style API that supports end-to-end Human-in-the-Loop recruitment workflow.

Stages:
1. JD Optimizer
2. Resume Screening
3. Interview Kit
4. Hiring Decision
5. Onboarding Plan

## Non-Negotiable Backend Requirements
- Keep LLM orchestration server-side.
- Use schema-validated request/response models.
- Persist workflow state and human actions.
- Persist audit events for all AI outputs and user decisions.
- Enforce reason capture for override/reject actions.

## Deliverables
1. FastAPI service scaffold under `backend/`.
2. API endpoints (MVP):
   - `POST /api/v1/jd/optimize`
   - `POST /api/v1/screening/run`
   - `GET /api/v1/screening/{job_id}`
   - `POST /api/v1/interview-kit/generate`
   - `POST /api/v1/hiring-decision/synthesize`
   - `POST /api/v1/onboarding/generate`
   - `POST /api/v1/workflows/{workflow_id}/actions`
   - `GET /api/v1/workflows/{workflow_id}/state`
   - `GET /api/v1/workflows/{workflow_id}/timeline`
   - `POST /api/v1/workflows/{workflow_id}/copilot/messages`
3. OpenAPI spec and typed schemas.
4. Persistence layer (Postgres recommended for MVP):
   - workflow runs
   - stage outputs
   - human actions
   - audit events
   - prompt version references
5. Async job handling for multi-candidate screening.
6. Export endpoints for CSV/PDF artifacts.
7. Tests:
   - unit tests for orchestration
   - contract tests for schemas
   - failure-path tests (malformed output, timeout/retry, partial failures)

## Implementation Guidance
- Reuse existing domain logic from `app/` rather than rewriting model prompts.
- Isolate infra concerns:
  - `api/routers`
  - `services/orchestrators`
  - `repositories`
  - `models/schemas`
  - `jobs`
- Add idempotency where practical for action writes.
- Log operational events without leaking sensitive candidate data.
- Use environment-based config for Azure OpenAI settings.

## HITL Action Contract
`POST /api/v1/workflows/{workflow_id}/actions` must support:
- `approve`
- `edit`
- `reject`
- `regenerate`
- `override`

Rules:
- `reject` and `override` require `reason`.
- Save before/after snapshots when state changes.
- Append audit timeline event on every accepted action.

Copilot message contract:
- Accept natural-language instructions per stage.
- Persist instruction text and parsed intent metadata.
- Return structured response:
  - explanation (`ask-why`)
  - proposed patch (`edit`/`regenerate`)
  - confidence and evidence references
- If instruction implies high-impact change, response must require explicit human confirmation action before state mutation.

## Acceptance Criteria
- Backend can drive all 5 stages for a single workflow.
- Every stage output is versioned and retrievable.
- Human actions update workflow state deterministically.
- Timeline endpoint shows complete provenance.
- API tests pass and OpenAPI is consumable by frontend.

## Constraints
- Do not expose credentials/tokens via responses.
- Do not couple endpoint logic directly to Streamlit session assumptions.
- Do not break API contracts without explicit version change notes.

## Output Format
When done, provide:
1. Changed file list
2. API endpoints and schema summary
3. Migration/setup notes (DB, env vars)
4. Test commands run and results
5. Known limitations or follow-up tasks
