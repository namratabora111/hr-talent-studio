# EatClub Talent Studio
## Angular + HITL Technical Draft (Implementation Handoff)

Date: 2026-04-30
Owner: Product + Engineering
Status: Draft for build kickoff

## 1) Goal
Build a production-grade AI-assisted recruitment platform with explicit Human-in-the-Loop (HITL) controls across the full workflow:

1. JD creation and optimization
2. CV screening and shortlist
3. Interview kit generation
4. Hiring decision and outbound email
5. Onboarding plan

This system is role-agnostic across the organization. It must support any open role as long as the user can provide a rough JD draft as the starting input.

The current Streamlit app is a validated prototype. The target system is Angular frontend + Python API backend with strong trust, audit, and governance mechanisms.

## 2) Product Positioning
- `Core statement`: AI copilot for recruiters, not AI recruiter.
- `Decision policy`: AI can recommend, humans decide.
- `Trust policy`: Every recommendation must include evidence and confidence, with explicit override capability.

## 3) Locked Scope (MVP)
### In Scope
- One authenticated recruiter workspace
- Generic role coverage across business functions (tech, operations, sales, people, finance, etc.)
- Candidate/requisition level workflow with stage state management
- Structured outputs from all 5 pipeline stages
- Per-stage HITL approval/override
- Audit events for all user and AI actions
- Export options: CSV + PDF
- Manual CV ingestion from local disk for MVP (user uploads or references local files)

### Out of Scope (MVP)
- ATS integrations (Greenhouse/Lever/Workday)
- Automated CV fetching from external platforms
- SSO and enterprise IAM
- Multi-tenant billing
- Real-time collaboration editing
- Full policy engine for legal compliance by country

## 3.1) MVP Ingestion Constraint and Roadmap
### MVP Constraint
- CV ingestion is manual by design in MVP.
- Users download CVs from source platforms and provide them to this application from local disk.
- This is an intentional tradeoff for faster implementation, predictable testing, and clearer privacy boundaries during demo phase.

### Phase-2 Connector Roadmap
- Introduce connector adapters for ATS and document platforms.
- Suggested integration targets:
  - ATS: Greenhouse, Lever, Workday
  - Document sources: Google Drive, OneDrive, mailbox ingestion
- Keep ingestion layer separate from decision orchestration so model logic remains unchanged when new sources are added.

## 4) Personas and Access
### Recruiter
- Executes workflow and makes final decisions
- Can override AI recommendations with reason
- Can request regeneration with instructions

### Hiring Manager
- Reviews curated outputs, interview kit, and onboarding plan
- Limited edit rights (configurable)

### Admin / Auditor
- Read access to full logs, prompt/version trace, and override history
- No direct candidate decision write by default

## 5) HITL Requirements (Non-Negotiable)
For each stage, UI must support:
- `AI output`: structured recommendation
- `Evidence`: cited snippets and source references
- `Confidence`: score + rationale
- `Human action`: accept, edit, reject, regenerate
- `Override reason`: mandatory on reject/edit of high-impact items
- `Audit record`: who, when, what changed, why

## 6) Stage-by-Stage Functional Requirements
### Stage 1: JD Optimizer
- Input: rough JD text
- AI output:
  - polished JD markdown
  - bias/clarity flags
  - screening scorecard (must-have, nice-to-have)
- HITL actions:
  - approve output
  - edit sections inline
  - reject and regenerate with instruction
- Required logs:
  - prompt version
  - output hash/version
  - user edits diff

### Stage 2: CV Screening + Shortlist
- Input:
  - approved JD + scorecard
  - selected candidates
- AI output:
  - ranked candidates
  - per-candidate strengths/gaps/risks
  - shortlist bias review summary
- HITL actions:
  - adjust candidate decision (`advance`, `hold`, `decline`)
  - add reviewer notes
  - force include/exclude with mandatory reason
- Required logs:
  - initial rank and final human-adjusted rank
  - fairness check snapshots

### Stage 3: Interview Kit
- Input:
  - shortlisted candidate + assessment
- AI output:
  - behavioral questions
  - rubric
  - candidate invite email draft
  - hiring manager brief
- HITL actions:
  - edit question set
  - regenerate specific question
  - approve final kit
- Required logs:
  - regenerated items and prompts
  - final approved kit version

### Stage 4: Hiring Decision
- Input:
  - panel notes + prior screening artifacts
- AI output:
  - decision recommendation (`hire`, `hire_with_conditions`, `no_hire`)
  - criterion-by-criterion reasoning
  - bias flags in panel notes
  - offer/decline email draft
- HITL actions:
  - set final decision
  - edit decision email
  - capture final rationale
- Required logs:
  - AI recommendation vs final decision
  - explicit override reason

### Stage 5: Onboarding Plan
- Input:
  - confirmed hire
  - start date
  - team roster
- AI output:
  - buddy match
  - welcome email
  - 30/60/90 plan
  - day-one schedule
- HITL actions:
  - edit/approve each section
  - regenerate section
- Required logs:
  - approved plan version
  - downstream edits

## 7) UX / UI Requirements (Angular)
- Use route-based workflow, not tab-coupled state.
- Persistent top context bar:
  - role, requisition, stage, status, last updated
- 3-panel working pattern:
  - left: worklist/navigation
  - center: stage workspace
  - right: copilot/evidence/history drawer (toggle)
- Every stage screen must clearly show:
  - AI recommendation
  - human decision status
  - pending required actions
- Decision controls must be explicit selection controls, not ambiguous CTA buttons.
- Provide draft autosave and unsaved changes indicator.

## 7.1) HITL Interaction Design (Mandatory)
- Use a guided decision workspace, not a free-form chatbot-only UX.
- Layout behavior:
  - center panel: primary artifact editor/view
  - right drawer: AI copilot, evidence citations, and timeline context
  - bottom composer: natural-language instruction input
- Required quick actions near each AI output:
  - `Accept`, `Edit`, `Reject`, `Regenerate`, `Ask Why`
- Chat/instruction support examples:
  - "rewrite this requirement to be less vague"
  - "why is candidate A above candidate B"
  - "regenerate question 3 with stakeholder-management focus"
- Any high-impact action (reject/override/edit decision) must trigger reason capture.
- Timeline must store:
  - user instruction text
  - resulting AI output delta/version
  - final human action

## 8) Target Architecture
### Frontend
- Angular (latest stable), TypeScript strict mode
- State: feature store per stage (`ComponentStore` or NgRx)
- UI components:
  - stage shell
  - decision panel
  - evidence viewer
  - audit timeline
  - exports panel

### Backend
- FastAPI wrapper around existing domain modules in `app/*.py`
- Keep LLM orchestration server-side
- Background jobs for multi-candidate screening
- Structured JSON responses with schema validation
- Ingestion adapter layer:
  - MVP adapter: local-disk/manual import
  - Phase-2 adapters: ATS and document-source connectors

### Storage (MVP)
- PostgreSQL for domain and audit records
- Object storage (optional MVP) for exported artifacts

## 9) API Contract (MVP)
### Orchestration
- `POST /api/v1/jd/optimize`
- `POST /api/v1/screening/run`
- `GET /api/v1/screening/{job_id}`
- `POST /api/v1/interview-kit/generate`
- `POST /api/v1/hiring-decision/synthesize`
- `POST /api/v1/onboarding/generate`

### HITL Actions
- `POST /api/v1/workflows/{workflow_id}/actions`
  - action types: `approve`, `edit`, `reject`, `regenerate`, `override`
- `GET /api/v1/workflows/{workflow_id}/timeline`
- `GET /api/v1/workflows/{workflow_id}/state`

### Exports
- `GET /api/v1/workflows/{workflow_id}/exports/shortlist.csv`
- `GET /api/v1/workflows/{workflow_id}/exports/report.pdf`

## 10) Core Data Model (MVP)
- `requisitions`
- `candidates`
- `workflow_runs`
- `stage_outputs`
- `human_actions`
- `audit_events`
- `prompt_versions`
- `generated_artifacts`

Minimum audit event fields:
- event_id
- workflow_id
- stage
- actor_id
- actor_role
- action_type
- before_snapshot (jsonb)
- after_snapshot (jsonb)
- reason
- created_at

## 11) Trust, Safety, Compliance
- PII redaction support in logs and exports
- Prompt/version traceability
- No browser exposure of LLM credentials
- Role-based authorization checks on all write operations
- Soft-delete and retention policy hooks

## 12) Quality Gates
### Backend
- Unit tests for each orchestrator endpoint
- Contract tests for response schema
- Failure-path tests:
  - malformed model output
  - timeout/retry
  - partial screening failures

### Frontend
- Component tests for decision controls
- E2E tests for full 5-stage happy path
- E2E tests for override and rejection flows

## 13) Delivery Plan (Parallel Streams)
### Sprint 0 (3-4 days)
- Finalize schemas, stage state machine, and API contracts
- Create design tokens and shared layout primitives

### Sprint 1
- Backend: JD + Screening endpoints + job execution + audit writes
- Frontend: App shell, auth stub, workflow state, JD + Screening UIs

### Sprint 2
- Backend: Interview Kit + Hiring Decision endpoints
- Frontend: Interview Kit + Hiring Decision UIs with HITL controls

### Sprint 3
- Backend: Onboarding + exports + timeline APIs
- Frontend: Onboarding UI + timeline/history + export flows

### Sprint 4
- Stabilization: bug fixes, UX polish, security pass, E2E + demo data

## 14) Parallel Agent Execution Plan (Claude Handoff)
### Agent A: Frontend (Angular)
Ownership:
- `frontend/*` (new Angular app)
- UI architecture, routing, components, state management, E2E tests

Deliverables:
- Stage pages with HITL controls
- Evidence panel + timeline viewer
- Export/download UX
- API client layer with strict types

### Agent B: Backend (FastAPI)
Ownership:
- `backend/*` (new FastAPI service)
- API contracts, orchestration, persistence, audit logging

Deliverables:
- Endpoint implementation for all stages
- Async screening job runner
- Postgres models and migrations
- OpenAPI spec + test suite

Integration rules:
- Shared `openapi.yaml` as source of truth
- Breaking contract change requires explicit version bump
- Daily integration check on main branch

## 15) Interview Demo Narrative (Use This)
- Problem: Recruitment is slow, inconsistent, and bias-prone.
- Solution: End-to-end AI copilot with mandatory human checkpoints.
- Differentiator: Explainable recommendations + override audit trail.
- Technical depth: Angular UI, FastAPI orchestration, typed contracts, evaluation gates.
- Outcome: Faster cycle time with stronger consistency and governance.

## 16) Acceptance Criteria for MVP Signoff
- Recruiter can complete all 5 stages in one workflow run.
- Every AI output can be accepted, edited, rejected, or regenerated.
- Override reason is captured and visible in timeline.
- Decision provenance is auditable end-to-end.
- Export outputs match approved human-final content.
- E2E tests pass for happy path and error path.
