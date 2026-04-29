"""Workflow action contract: approve/edit/reject/regenerate/override + reason rules."""

from __future__ import annotations


def _create_workflow_with_jd(client, headers) -> str:
    r = client.post("/api/v1/jd/optimize", json={"rough_jd": "x" * 50}, headers=headers)
    return r.json()["workflow_id"]


def test_approve_transitions_to_approved(client, actor_headers, llm):
    wf = _create_workflow_with_jd(client, actor_headers)
    r = client.post(
        f"/api/v1/workflows/{wf}/actions",
        json={"stage": "jd_optimize", "action": "approve"},
        headers=actor_headers,
    )
    assert r.status_code == 200
    assert r.json()["new_state"]["status"] == "approved"


def test_reject_requires_reason(client, actor_headers, llm):
    wf = _create_workflow_with_jd(client, actor_headers)
    r = client.post(
        f"/api/v1/workflows/{wf}/actions",
        json={"stage": "jd_optimize", "action": "reject"},
        headers=actor_headers,
    )
    assert r.status_code == 422


def test_reject_with_reason_records_in_timeline(client, actor_headers, llm):
    wf = _create_workflow_with_jd(client, actor_headers)
    r = client.post(
        f"/api/v1/workflows/{wf}/actions",
        json={"stage": "jd_optimize", "action": "reject", "reason": "tone too aggressive"},
        headers=actor_headers,
    )
    assert r.status_code == 200
    assert r.json()["new_state"]["status"] == "rejected"
    assert r.json()["event"]["reason"] == "tone too aggressive"

    tl = client.get(f"/api/v1/workflows/{wf}/timeline", headers=actor_headers).json()
    assert any(e.get("reason") == "tone too aggressive" for e in tl["events"])


def test_override_requires_reason(client, actor_headers, llm):
    wf = _create_workflow_with_jd(client, actor_headers)
    r = client.post(
        f"/api/v1/workflows/{wf}/actions",
        json={"stage": "jd_optimize", "action": "override"},
        headers=actor_headers,
    )
    assert r.status_code == 422
    r = client.post(
        f"/api/v1/workflows/{wf}/actions",
        json={
            "stage": "jd_optimize",
            "action": "override",
            "reason": "Recruiter judgement supersedes AI rec",
        },
        headers=actor_headers,
    )
    assert r.status_code == 200


def test_edit_writes_new_version(client, actor_headers, llm):
    wf = _create_workflow_with_jd(client, actor_headers)
    state = client.get(f"/api/v1/workflows/{wf}/state", headers=actor_headers).json()
    out_id = next(s for s in state["stages"] if s["stage"] == "jd_optimize")["current_output"][
        "output_id"
    ]

    r = client.post(
        f"/api/v1/workflows/{wf}/actions",
        json={
            "stage": "jd_optimize",
            "action": "edit",
            "target_output_id": out_id,
            "edited_payload": {"polished_jd_markdown": "# Edited\n", "scorecard": {}},
        },
        headers=actor_headers,
    )
    assert r.status_code == 200
    assert r.json()["new_state"]["status"] == "approved"


def test_action_on_pending_stage_is_409(client, actor_headers, llm):
    wf = _create_workflow_with_jd(client, actor_headers)
    r = client.post(
        f"/api/v1/workflows/{wf}/actions",
        json={"stage": "screening", "action": "approve"},
        headers=actor_headers,
    )
    assert r.status_code == 409
    assert r.json()["code"] == "stage_not_ready"


def test_idempotency_replay_returns_same_event(client, actor_headers, llm):
    wf = _create_workflow_with_jd(client, actor_headers)
    body = {
        "stage": "jd_optimize",
        "action": "approve",
        "idempotency_key": "key-abc",
    }
    r1 = client.post(f"/api/v1/workflows/{wf}/actions", json=body, headers=actor_headers)
    r2 = client.post(f"/api/v1/workflows/{wf}/actions", json=body, headers=actor_headers)
    assert r1.status_code == 200 and r2.status_code == 200
    assert r1.json()["event"]["event_id"] == r2.json()["event"]["event_id"]


def test_unknown_workflow_404(client, actor_headers):
    r = client.post(
        "/api/v1/workflows/wf_missing/actions",
        json={"stage": "jd_optimize", "action": "approve"},
        headers=actor_headers,
    )
    assert r.status_code == 404
