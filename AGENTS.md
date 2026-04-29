## EatClub Talent Studio - Project Rules

This project is independent from any MIDAS/DA-DESK codebase. Do not import assumptions, terminology, or implementation patterns from other repos unless explicitly requested.

## Product Intent

- Build an AI-assisted recruitment copilot with mandatory Human-in-the-Loop (HITL) controls.
- AI provides recommendations; humans make final decisions.
- Every high-impact action must be explainable and auditable.

## Source of Truth

- Primary implementation brief: `docs/angular-migration-technical-draft.md`
- If code and brief diverge, update code to match the brief unless a new documented decision supersedes it.

## Architecture Constraints

- Frontend: Angular (TypeScript strict mode).
- Backend: FastAPI (Python 3.11+).
- LLM calls must remain backend-side.
- Never expose Azure OpenAI credentials or token flows to browser clients.

## HITL Requirements (Non-Negotiable)

Every stage must support:
- AI recommendation
- Evidence display
- Confidence indicator
- Human decision (`approve`, `edit`, `reject`, `regenerate`, `override`)
- Mandatory reason capture for overrides/rejections
- Audit timeline entry

## Stage Coverage

The product must cover these stages end-to-end:
1. JD optimization
2. CV screening + shortlist
3. Interview kit generation
4. Hiring decision + email
5. Onboarding plan

## Data and Compliance Rules

- Use structured audit events for all AI outputs and human actions.
- Minimize PII in logs; redact sensitive fields where possible.
- Ensure role-based access checks on write endpoints.
- Keep clear prompt/version traceability for generated outputs.

## Engineering Workflow

- Prefer incremental, test-backed delivery in small slices.
- For bug fixes: reproduce with a failing test first, then fix, then rerun tests.
- Run relevant tests before marking work complete.
- Keep contracts typed and explicit (OpenAPI + generated TS types recommended).

## Collaboration Rules for Multi-Agent Work

- Frontend and backend agents must treat OpenAPI as shared contract.
- Any contract-breaking change requires explicit version bump and changelog note.
- Do not edit unrelated files or refactor beyond assigned scope without approval.
- If parallel edits conflict, prefer preserving behavior and reconciling contracts first.

## Out of Scope for MVP

- ATS integrations
- SSO/IAM enterprise rollout
- Multi-tenant billing
- Country-specific legal policy engine

