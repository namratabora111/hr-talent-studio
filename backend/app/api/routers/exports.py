"""Export router (CSV + PDF artifacts).

Responses are streamed file bytes; OpenAPI documents the binary content type only.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import Response

from ...schemas.common import ErrorResponse
from ..deps import ActorDep

router = APIRouter(prefix="/workflows", tags=["exports"])


@router.get(
    "/{workflow_id}/exports/shortlist.csv",
    responses={
        200: {"content": {"text/csv": {}}, "description": "Shortlist CSV."},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse, "description": "Screening not yet completed."},
    },
    summary="Download the human-final shortlist as CSV.",
    response_class=Response,
)
def export_shortlist_csv(workflow_id: str, actor: ActorDep) -> Response:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Shortlist export not yet wired — contract is stable.",
    )


@router.get(
    "/{workflow_id}/exports/report.pdf",
    responses={
        200: {"content": {"application/pdf": {}}, "description": "Workflow report PDF."},
        404: {"model": ErrorResponse},
    },
    summary="Download a branded PDF report of the approved artifacts for this workflow.",
    response_class=Response,
)
def export_report_pdf(workflow_id: str, actor: ActorDep) -> Response:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Report export not yet wired — contract is stable.",
    )
