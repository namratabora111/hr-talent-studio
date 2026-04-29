"""End-to-end happy path through all 5 stages, plus copilot + exports."""

from __future__ import annotations

import time


def _wait_for(client, job_id: str, headers, timeout: float = 5.0) -> dict:
    deadline = time.time() + timeout
    while time.time() < deadline:
        r = client.get(f"/api/v1/screening/{job_id}", headers=headers).json()
        if r["status"] in ("completed", "failed", "partial"):
            return r
        time.sleep(0.05)
    raise AssertionError(f"job {job_id} did not finish in {timeout}s")


def test_full_pipeline(client, actor_headers, llm):
    # 1. JD
    r = client.post(
        "/api/v1/jd/optimize",
        json={"rough_jd": "x" * 50, "role_title": "Senior Backend Engineer"},
        headers=actor_headers,
    )
    assert r.status_code == 200, r.text
    wf = r.json()["workflow_id"]

    client.post(
        f"/api/v1/workflows/{wf}/actions",
        json={"stage": "jd_optimize", "action": "approve"},
        headers=actor_headers,
    )

    # 2. Screening
    job_id = client.post(
        "/api/v1/screening/run",
        json={
            "workflow_id": wf,
            "jd_markdown": "# JD\n\nA reasonably complete job description text body.",
            "candidates": [
                {"candidate_id": "c1", "display_name": "Sarah", "cv_text": "cv " * 10}
            ],
        },
        headers=actor_headers,
    ).json()["job_id"]
    _wait_for(client, job_id, actor_headers)
    client.post(
        f"/api/v1/workflows/{wf}/actions",
        json={"stage": "screening", "action": "approve"},
        headers=actor_headers,
    )

    # 3. Interview kit
    r = client.post(
        "/api/v1/interview-kit/generate",
        json={"workflow_id": wf, "candidate_id": "c1"},
        headers=actor_headers,
    )
    assert r.status_code == 200, r.text
    assert r.json()["output"]["behavioural_questions"]

    # 4. Hiring decision
    r = client.post(
        "/api/v1/hiring-decision/synthesize",
        json={
            "workflow_id": wf,
            "candidate_id": "c1",
            "panel_notes": "Strong on Python; communicates clearly.",
        },
        headers=actor_headers,
    )
    assert r.status_code == 200
    assert r.json()["output"]["recommendation"] == "hire"
    client.post(
        f"/api/v1/workflows/{wf}/actions",
        json={"stage": "hiring_decision", "action": "approve"},
        headers=actor_headers,
    )

    # 5. Onboarding
    r = client.post(
        "/api/v1/onboarding/generate",
        json={"workflow_id": wf, "candidate_id": "c1", "start_date": "2026-05-15"},
        headers=actor_headers,
    )
    assert r.status_code == 200
    assert r.json()["output"]["buddy_match"]["name"] == "Alex"

    # Copilot
    r = client.post(
        f"/api/v1/workflows/{wf}/copilot/messages",
        json={"stage": "screening", "instruction": "Why is candidate c1 ranked first?"},
        headers=actor_headers,
    )
    assert r.status_code == 200
    assert r.json()["intent"] == "ask_why"
    assert r.json()["requires_human_confirmation"] is False

    r = client.post(
        f"/api/v1/workflows/{wf}/copilot/messages",
        json={
            "stage": "interview_kit",
            "instruction": "Regenerate question b1 with stakeholder-management focus.",
            "target_output_id": "so_anything",
            "target_item_ref": "b1",
        },
        headers=actor_headers,
    )
    assert r.status_code == 200
    assert r.json()["intent"] == "regenerate"
    assert r.json()["requires_human_confirmation"] is True

    # Exports
    r = client.get(
        f"/api/v1/workflows/{wf}/exports/shortlist.csv", headers=actor_headers
    )
    assert r.status_code == 200
    assert "candidate_id" in r.text
    assert "Sarah" in r.text

    r = client.get(f"/api/v1/workflows/{wf}/exports/report.pdf", headers=actor_headers)
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/pdf"
    assert r.content[:5] == b"%PDF-"
