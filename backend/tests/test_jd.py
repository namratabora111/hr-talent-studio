"""JD optimizer happy + failure paths."""

from __future__ import annotations

import pytest

from backend.app.services import llm_adapter


def test_optimize_creates_workflow_and_persists_output(client, actor_headers, llm):
    body = {"role_title": "Senior Backend Engineer", "rough_jd": "x" * 50}
    r = client.post("/api/v1/jd/optimize", json=body, headers=actor_headers)
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["workflow_id"].startswith("wf_")
    assert data["version"] == 1
    assert data["output"]["scorecard"]["must_have"][0]["label"] == "Python depth"
    assert data["prompt_version"]["sha256"]

    state = client.get(f"/api/v1/workflows/{data['workflow_id']}/state", headers=actor_headers)
    assert state.status_code == 200
    stages = {s["stage"]: s for s in state.json()["stages"]}
    assert stages["jd_optimize"]["status"] == "awaiting_decision"

    timeline = client.get(
        f"/api/v1/workflows/{data['workflow_id']}/timeline", headers=actor_headers
    )
    assert timeline.status_code == 200
    events = timeline.json()["events"]
    assert any("AI generated JD" in e["summary"] for e in events)


def test_optimize_short_input_validation(client, actor_headers):
    r = client.post(
        "/api/v1/jd/optimize", json={"rough_jd": "short"}, headers=actor_headers
    )
    assert r.status_code == 422


def test_optimize_attaches_to_existing_workflow(client, actor_headers, llm):
    r1 = client.post(
        "/api/v1/jd/optimize", json={"rough_jd": "x" * 50}, headers=actor_headers
    )
    wf_id = r1.json()["workflow_id"]

    r2 = client.post(
        "/api/v1/jd/optimize",
        json={"workflow_id": wf_id, "rough_jd": "y" * 50},
        headers=actor_headers,
    )
    assert r2.status_code == 200
    assert r2.json()["workflow_id"] == wf_id
    assert r2.json()["version"] == 2


def test_optimize_unknown_workflow_returns_404(client, actor_headers, llm):
    r = client.post(
        "/api/v1/jd/optimize",
        json={"workflow_id": "wf_does_not_exist", "rough_jd": "x" * 50},
        headers=actor_headers,
    )
    assert r.status_code == 404
    assert r.json()["code"] == "workflow_not_found"


def test_malformed_model_output_returns_502(client, actor_headers, llm, monkeypatch):
    # Drop a required key from the model output.
    bad = dict(llm["jd_output"])
    bad.pop("polished_jd_markdown")
    llm["jd_output"] = bad
    r = client.post("/api/v1/jd/optimize", json={"rough_jd": "x" * 50}, headers=actor_headers)
    assert r.status_code == 502
    assert r.json()["code"] == "model_output_invalid"


def test_model_call_error_returns_502(client, actor_headers, monkeypatch):
    """Underlying domain module raises -> _safe wraps -> 502 ModelOutputError."""
    from app import jd_optimiser as jd_proto

    def boom(_rough_jd):
        raise TimeoutError("simulated timeout")

    monkeypatch.setattr(jd_proto, "optimise_jd", boom)
    r = client.post("/api/v1/jd/optimize", json={"rough_jd": "x" * 50}, headers=actor_headers)
    assert r.status_code == 502
    assert r.json()["code"] == "model_output_invalid"


def test_auditor_role_cannot_write(client, llm):
    r = client.post(
        "/api/v1/jd/optimize",
        json={"rough_jd": "x" * 50},
        headers={"X-Actor-Id": "a-1", "X-Actor-Role": "auditor"},
    )
    assert r.status_code == 403
