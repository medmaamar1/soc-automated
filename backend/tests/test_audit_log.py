import pytest
from backend.main import app
from backend.schemas.models import AuditLogEntry
from backend.app_state import AUDIT_LOG
from fastapi.testclient import TestClient
from datetime import datetime

client = TestClient(app)

def test_audit_log_add_and_get():
    AUDIT_LOG.clear()
    entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "user": "alice",
        "action": "login",
        "resource": "dashboard",
        "details": {"ip": "127.0.0.1"}
    }
    r = client.post("/api/audit/logs", json=entry)
    assert r.status_code == 200
    assert r.json()["ok"] is True
    r2 = client.get("/api/audit/logs?limit=10")
    assert r2.status_code == 200
    logs = r2.json()
    assert len(logs) >= 1
    assert logs[0]["user"] == "alice"
    assert logs[0]["action"] == "login"
    assert logs[0]["resource"] == "dashboard"
    assert logs[0]["details"]["ip"] == "127.0.0.1"
