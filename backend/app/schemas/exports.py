"""Export envelope schemas (used in OpenAPI for documentation only — actual responses
are streamed file bytes)."""

from __future__ import annotations

from pydantic import BaseModel


class ExportNotReadyResponse(BaseModel):
    code: str = "export_not_ready"
    message: str
