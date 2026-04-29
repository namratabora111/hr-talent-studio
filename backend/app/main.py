"""FastAPI application factory."""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .api.routers import (
    copilot,
    exports,
    hiring_decision,
    interview_kit,
    jd,
    me,
    onboarding,
    screening,
    workflows,
)
from .core.config import get_settings
from .core.errors import DomainError
from .core.logging import configure_logging, get_logger


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)
    log = get_logger("main")

    app = FastAPI(
        title=settings.api_title,
        version=settings.api_version,
        description=(
            "EatClub Talent Studio API. Human-in-the-loop recruitment workflow:\n\n"
            "1. JD optimization\n2. Resume screening\n3. Interview kit\n4. Hiring decision\n5. Onboarding plan\n\n"
            "All write actions require an actor identity (`X-Actor-Id`, `X-Actor-Role`). "
            "Reject and override actions require a non-empty reason and produce audit timeline events."
        ),
        openapi_url=f"{settings.api_prefix}/openapi.json",
        docs_url=f"{settings.api_prefix}/docs",
        redoc_url=f"{settings.api_prefix}/redoc",
    )

    if settings.cors_allow_origins or settings.cors_allow_origin_regex:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=list(settings.cors_allow_origins),
            allow_origin_regex=settings.cors_allow_origin_regex or None,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    @app.exception_handler(DomainError)
    async def _domain_error_handler(_: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.http_status,
            content={"code": exc.code, "message": exc.message},
        )

    @app.get("/healthz", tags=["meta"], summary="Liveness probe.")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    api_prefix = settings.api_prefix
    app.include_router(me.router, prefix=api_prefix)
    app.include_router(jd.router, prefix=api_prefix)
    app.include_router(screening.router, prefix=api_prefix)
    app.include_router(interview_kit.router, prefix=api_prefix)
    app.include_router(hiring_decision.router, prefix=api_prefix)
    app.include_router(onboarding.router, prefix=api_prefix)
    app.include_router(workflows.router, prefix=api_prefix)
    app.include_router(copilot.router, prefix=api_prefix)
    app.include_router(exports.router, prefix=api_prefix)

    log.info("FastAPI app initialized title=%s version=%s", settings.api_title, settings.api_version)
    return app


app = create_app()
