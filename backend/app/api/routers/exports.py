"""Export router (CSV + PDF artifacts)."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import Response

from ...schemas.common import ErrorResponse
from ...services import exports as exports_service
from ..deps import ActorDep, SessionDep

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
def export_shortlist_csv(
    workflow_id: str, session: SessionDep, actor: ActorDep
) -> Response:
    body = exports_service.shortlist_csv(session, workflow_id)
    return Response(
        content=body,
        media_type="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="shortlist-{workflow_id}.csv"',
        },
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
def export_report_pdf(
    workflow_id: str, session: SessionDep, actor: ActorDep
) -> Response:
    body = exports_service.report_pdf(session, workflow_id)
    return Response(
        content=body,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="report-{workflow_id}.pdf"',
        },
    )
