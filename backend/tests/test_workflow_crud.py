"""Workflow create / list / me endpoints."""

from __future__ import annotations


def test_me_returns_dev_recruiter(client):
    r = client.get("/api/v1/me")
    assert r.status_code == 200
    data = r.json()
    assert data == {
        "actor_id": "dev-recruiter-1",
        "actor_role": "recruiter",
        "display_name": "Demo Recruiter",
    }


def test_create_workflow_returns_summary(client, actor_headers):
    r = client.post(
        "/api/v1/workflows",
        json={"role_title": "Senior Backend Engineer"},
        headers=actor_headers,
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["workflow_id"].startswith("wf_")
    assert body["role_title"] == "Senior Backend Engineer"
    assert body["created_at"]


def test_create_then_state_works(client, actor_headers):
    wf_id = client.post(
        "/api/v1/workflows", json={}, headers=actor_headers
    ).json()["workflow_id"]
    r = client.get(f"/api/v1/workflows/{wf_id}/state", headers=actor_headers)
    assert r.status_code == 200
    stages = {s["stage"] for s in r.json()["stages"]}
    assert stages == {"jd_optimize", "screening", "interview_kit", "hiring_decision", "onboarding"}


def test_create_audit_event_recorded(client, actor_headers):
    wf_id = client.post(
        "/api/v1/workflows",
        json={"role_title": "Ops Lead"},
        headers=actor_headers,
    ).json()["workflow_id"]
    tl = client.get(f"/api/v1/workflows/{wf_id}/timeline", headers=actor_headers).json()
    assert any("created" in e["summary"].lower() for e in tl["events"])


def test_list_workflows_pagination(client, actor_headers):
    for i in range(3):
        client.post(
            "/api/v1/workflows",
            json={"role_title": f"role-{i}"},
            headers=actor_headers,
        )

    r = client.get("/api/v1/workflows?page=1&page_size=2", headers=actor_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 3
    assert body["page"] == 1
    assert body["page_size"] == 2
    assert len(body["items"]) == 2

    r2 = client.get("/api/v1/workflows?page=2&page_size=2", headers=actor_headers)
    assert len(r2.json()["items"]) == 1


def test_list_workflows_empty(client, actor_headers):
    r = client.get("/api/v1/workflows", headers=actor_headers)
    assert r.status_code == 200
    assert r.json() == {"items": [], "total": 0, "page": 1, "page_size": 20}


def test_create_requires_writer_role(client):
    r = client.post(
        "/api/v1/workflows",
        json={},
        headers={"X-Actor-Id": "a-1", "X-Actor-Role": "auditor"},
    )
    assert r.status_code == 403
