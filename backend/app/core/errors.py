"""Domain error types for orchestrator and workflow layers."""

from __future__ import annotations


class DomainError(Exception):
    """Base error class for backend domain failures."""

    http_status: int = 400

    def __init__(self, message: str, *, code: str = "domain_error") -> None:
        super().__init__(message)
        self.code = code
        self.message = message


class WorkflowNotFoundError(DomainError):
    http_status = 404

    def __init__(self, workflow_id: str) -> None:
        super().__init__(
            f"Workflow {workflow_id} not found.", code="workflow_not_found"
        )


class StageNotReadyError(DomainError):
    http_status = 409

    def __init__(self, stage: str, current_state: str) -> None:
        super().__init__(
            f"Stage {stage} is not ready for this action (current state={current_state}).",
            code="stage_not_ready",
        )


class ReasonRequiredError(DomainError):
    http_status = 422

    def __init__(self, action: str) -> None:
        super().__init__(
            f"Action {action!r} requires a non-empty reason.",
            code="reason_required",
        )


class ModelOutputError(DomainError):
    http_status = 502

    def __init__(self, message: str) -> None:
        super().__init__(message, code="model_output_invalid")


class ScreeningJobNotFoundError(DomainError):
    http_status = 404

    def __init__(self, job_id: str) -> None:
        super().__init__(
            f"Screening job {job_id} not found.", code="screening_job_not_found"
        )
