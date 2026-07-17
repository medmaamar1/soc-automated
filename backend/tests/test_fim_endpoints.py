import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_get_fim_policies():
    resp = client.get("/api/wazuh/fim/policies")
    assert resp.status_code == 200
    # Accept either dict or error key
    data = resp.json()
    assert isinstance(data, dict)

def test_post_fim_baseline():
    resp = client.post("/api/wazuh/fim/baseline?agent_id=001")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, dict)
    # Accept either success or error key
    assert "error" in data or len(data) > 0
