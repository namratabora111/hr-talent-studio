"""Screening run + status, including partial-failure isolation."""

from __future__ import annotations

import time


def _wf(client, headers) -> str:
    r = client.post("/api/v1/jd/optimize", json={"rough_jd": "x" * 50}, headers=headers)
    return r.json()["workflow_id"]


def _wait_for(client, job_id: str, headers, timeout: float = 5.0) -> dict:
    deadline = time.time() + timeout
    while time.time() < deadline:
        r = client.get(f"/api/v1/screening/{job_id}", headers=headers)
        body = r.json()
        if body["status"] in ("completed", "failed", "partial"):
            return body
        time.sleep(0.05)
    raise AssertionError(f"job {job_id} did not finish in {timeout}s; last={body}")


def test_screening_run_then_status_completed(client, actor_headers, llm):
    wf = _wf(client, actor_headers)
    body = {
        "workflow_id": wf,
        "jd_markdown": "# JD\n\nThis is a substantive job description with enough text to clear validation.",
        "candidates": [
            {"candidate_id": "c1", "display_name": "Sarah", "cv_text": "cv text " * 5},
            {"candidate_id": "c2", "display_name": "Marcus", "cv_text": "cv text2 " * 5},
        ],
    }
    r = client.post("/api/v1/screening/run", json=body, headers=actor_headers)
    assert r.status_code == 202
    job_id = r.json()["job_id"]
    assert r.json()["status"] == "queued"

    final = _wait_for(client, job_id, actor_headers)
    assert final["status"] == "completed"
    assert final["candidates_completed"] == 2
    assert len(final["result"]["assessments"]) == 2
    assert final["result"]["bias_review"]["summary"]


def test_screening_partial_failure_isolated(client, actor_headers, llm):
    wf = _wf(client, actor_headers)
    bad_cv = "doomed cv " * 5
    llm["screening_failures"].add(bad_cv)
    body = {
        "workflow_id": wf,
        "jd_markdown": "# JD\n\nA reasonably complete job description text body.",
        "candidates": [
            {"candidate_id": "c1", "display_name": "Sarah", "cv_text": "good cv " * 5},
            {"candidate_id": "c2", "display_name": "Bad", "cv_text": bad_cv},
        ],
    }
    job_id = client.post("/api/v1/screening/run", json=body, headers=actor_headers).json()["job_id"]
    final = _wait_for(client, job_id, actor_headers)
    assert final["status"] == "partial"
    assert len(final["result"]["assessments"]) == 1
    assert final["result"]["errors"][0]["candidate_id"] == "c2"


def test_screening_status_404(client, actor_headers, llm):
    r = client.get("/api/v1/screening/sj_missing", headers=actor_headers)
    assert r.status_code == 404


def test_screening_run_unknown_workflow_404(client, actor_headers, llm):
    body = {
        "workflow_id": "wf_missing",
        "jd_markdown": "# JD\n\nA reasonably complete job description text body.",
        "candidates": [
            {"candidate_id": "c1", "display_name": "Sarah", "cv_text": "cv " * 10}
        ],
    }
    r = client.post("/api/v1/screening/run", json=body, headers=actor_headers)
    assert r.status_code == 404
