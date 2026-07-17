import pytest
from fastapi.testclient import TestClient
import backend.main as main
from datetime import datetime

client = TestClient(main.app)

# Helper: minimal incident payload
def make_incident(alert_id="test1"):
    return {
        "alert_id": alert_id,
        "timestamp": datetime.utcnow().isoformat(),
        "severity": "medium",
        "detection_type": "anomaly",
        "technique_ids": ["T1003"],
        "indicators": {"source_ip": "1.2.3.4"},
        "confidence_score": 0.7,
        "raw_log": "test log",
        "explanation": {"executive_summary": "Test"},
        "recommended_actions": [],
        "assigned_to": None,
        "escalation_level": None,
        "timeline": []
    }

def test_create_and_get_incident():
    payload = make_incident("unit1")
    r = client.post("/api/incidents", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert data["alert_id"] == "unit1"

    r2 = client.get(f"/api/incidents/unit1")
    assert r2.status_code == 200
    assert r2.json()["alert_id"] == "unit1"

def test_update_assignment_and_escalation():
    payload = make_incident("unit2")
    client.post("/api/incidents", json=payload)
    update = {"assigned_to": "bob", "escalation_level": "tier2"}
    r = client.patch("/api/incidents/unit2", json=update)
    assert r.status_code == 200
    data = r.json()
    assert data["assigned_to"] == "bob"
    assert data["escalation_level"] == "tier2"

def test_add_timeline_event():
    payload = make_incident("unit3")
    client.post("/api/incidents", json=payload)
    event = {"time": datetime.utcnow().isoformat(), "event": "Investigated", "user": "bob"}
    r = client.patch("/api/incidents/unit3", json={"timeline_event": event})
    assert r.status_code == 200
    data = r.json()
    assert any(e["event"] == "Investigated" for e in data["timeline"])

def test_delete_incident():
    payload = make_incident("unit4")
    client.post("/api/incidents", json=payload)
    r = client.delete("/api/incidents/unit4")
    assert r.status_code == 200
    r2 = client.get("/api/incidents/unit4")
    assert r2.status_code == 404

def test_list_incidents():
    r = client.get("/api/incidents")
    assert r.status_code == 200
    assert isinstance(r.json(), list)
