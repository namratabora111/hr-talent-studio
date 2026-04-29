"""Backend runtime configuration. Reads from env, falls back to safe local defaults."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[3]
BACKEND_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    api_title: str = "EatClub Talent Studio API"
    api_version: str = "0.1.0"
    api_prefix: str = "/api/v1"

    database_url: str = field(
        default_factory=lambda: os.environ.get(
            "DATABASE_URL", f"sqlite:///{BACKEND_ROOT / 'eatclub.db'}"
        )
    )

    azure_openai_service: str | None = field(
        default_factory=lambda: os.environ.get("AZURE_OPENAI_SERVICE")
    )
    azure_openai_deployment: str | None = field(
        default_factory=lambda: os.environ.get("AZURE_OPENAI_CHATGPT_DEPLOYMENT")
    )

    cors_allow_origins: tuple[str, ...] = field(
        default_factory=lambda: tuple(
            o.strip()
            for o in os.environ.get("CORS_ALLOW_ORIGINS", "").split(",")
            if o.strip()
        )
    )
    # Default regex matches any http(s)://localhost(:port)? and 127.0.0.1(:port)?
    # so dev servers on arbitrary ports just work. Production overrides via env.
    cors_allow_origin_regex: str = field(
        default_factory=lambda: os.environ.get(
            "CORS_ALLOW_ORIGIN_REGEX",
            r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
        )
    )

    log_level: str = field(default_factory=lambda: os.environ.get("LOG_LEVEL", "INFO"))


def get_settings() -> Settings:
    return Settings()
