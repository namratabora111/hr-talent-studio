# EatClub Talent Studio — Backend (FastAPI)

Sprint 0 / Day 1 scaffold. Wraps existing `app/*.py` domain logic in a typed,
auditable HTTP API for the Angular frontend.

## Layout

```
backend/
├── app/
│   ├── api/routers/        # FastAPI routers (one per domain area)
│   ├── core/               # config, auth, errors, logging
│   ├── jobs/               # async job runners (screening)
│   ├── models/             # SQLAlchemy ORM models
│   ├── repositories/       # data access
│   ├── schemas/            # Pydantic request/response models
│   └── services/           # workflow state, audit, orchestrators
├── scripts/export_openapi.py   # dumps openapi.yaml + openapi.json
├── tests/
└── openapi.yaml            # generated; shared contract for frontend
```

## Run

```bash
uv sync --project backend
uv run --project backend uvicorn backend.app.main:app --reload --port 8000
```

OpenAPI docs: http://localhost:8000/api/v1/docs

## Generate / refresh openapi.yaml

```bash
uv run --project backend python -m backend.scripts.export_openapi
```

Frontend consumes `backend/openapi.yaml` as the contract source. Any breaking
change requires a version bump in `app/core/config.py::Settings.api_version`
plus a changelog note.

## Auth (MVP stub)

Every write endpoint expects `X-Actor-Id` and `X-Actor-Role` headers. Roles:
`recruiter`, `hiring_manager`, `admin`, `auditor`. Reject/override actions
require a non-empty `reason`.

## Status

Day 1 deliverable:
- Service scaffold ✓
- Pydantic schemas for all 5 stages + workflow + copilot ✓
- Router signatures for every contract endpoint ✓
- `openapi.yaml` published ✓
- Persistence + orchestrators + tests: in-flight (next checkpoint)
