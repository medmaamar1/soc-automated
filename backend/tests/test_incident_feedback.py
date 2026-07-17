import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.app_state import INCIDENTS
from datetime import datetime

client = TestClient(app)

def test_add_and_get_feedback():
    # Ensure demo incident exists
    alert_id = "a1b2c3d4"
    assert alert_id in INCIDENTS
    feedback = {
        "user": "analyst1",
        "type": "up",
        "comment": "Clear explanation.",
    }
    # Submit feedback
    resp = client.post(f"/api/incidents/{alert_id}/feedback", json=feedback)
    assert resp.status_code == 200
    data = resp.json()
    assert data["ok"] is True
    assert data["feedback"]["type"] == "up"
    # Check feedback is stored
    resp2 = client.get(f"/api/incidents/{alert_id}")
    assert resp2.status_code == 200
    incident = resp2.json()
    assert any(fb["type"] == "up" and fb["user"] == "analyst1" for fb in incident["feedback"])
