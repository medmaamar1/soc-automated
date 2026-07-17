"""
test_wazuh_agent_crud.py
------------------------
Test CRUD API endpoints for Wazuh agents using FastAPI TestClient.
"""
import sys
import os
import json
import pytest
from fastapi.testclient import TestClient
import tempfile

# Ensure backend directory is in path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from main import app


client = TestClient(app)

# Temp file to persist agent ID between tests
AGENT_ID_FILE = os.path.join(tempfile.gettempdir(), "wazuh_created_agent_id.txt")

@pytest.mark.order(1)
def test_create_agent():
    """Test creating a new agent."""
    import uuid
    unique_name = f"test-agent-crud-{uuid.uuid4().hex[:8]}"
    response = client.post("/api/wazuh/agents", json={"name": unique_name})
    assert response.status_code == 201, f"Create failed: {response.text}"
    data = response.json()
    assert "id" in data and "key" in data
    global created_agent_id
    created_agent_id = data["id"]
    # Persist agent ID to temp file for other tests
    with open(AGENT_ID_FILE, "w") as f:
        f.write(created_agent_id)

@pytest.mark.order(2)
def test_get_agent():
    """Test retrieving the created agent."""
    agent_id = globals().get("created_agent_id")
    if not agent_id and os.path.exists(AGENT_ID_FILE):
        with open(AGENT_ID_FILE) as f:
            agent_id = f.read().strip()
    assert agent_id, "No agent_id from create test"
    response = client.get(f"/api/wazuh/agents/{agent_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == agent_id

@pytest.mark.order(3)
def test_update_agent_group():
    """Test assigning the agent to a group."""
    agent_id = globals().get("created_agent_id")
    if not agent_id and os.path.exists(AGENT_ID_FILE):
        with open(AGENT_ID_FILE) as f:
            agent_id = f.read().strip()
    assert agent_id, "No agent_id from create test"
    response = client.put(f"/api/wazuh/agents/{agent_id}/group", json={"group_id": "default"})
    assert response.status_code == 200
    data = response.json()
    assert "affected_items" in data or data == {}

@pytest.mark.order(4)
def test_delete_agent():
    """Test deleting the created agent."""
    agent_id = globals().get("created_agent_id")
    if not agent_id and os.path.exists(AGENT_ID_FILE):
        with open(AGENT_ID_FILE) as f:
            agent_id = f.read().strip()
    assert agent_id, "No agent_id from create test"
    response = client.delete(f"/api/wazuh/agents/{agent_id}")
    assert response.status_code == 200
    data = response.json()
    assert "affected_items" in data or data == {}
