"""
test_mitre_endpoints.py
-----------------------
Test MITRE ATT&CK endpoints for the SOC Automated platform.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_mitre_stats():
    """Test MITRE statistics endpoint."""
    response = client.get("/api/wazuh/mitre/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_alerts" in data
    assert "techniques_observed" in data
    assert "tactics_covered" in data
    print("✅ test_mitre_stats passed")


def test_mitre_tactics():
    """Test MITRE tactics endpoint."""
    response = client.get("/api/wazuh/mitre/tactics")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    print("✅ test_mitre_tactics passed")


def test_mitre_alerts():
    """Test MITRE alerts endpoint."""
    response = client.get("/api/wazuh/mitre/alerts")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    print("✅ test_mitre_alerts passed")


def test_mitre_alerts_with_tactic():
    """Test MITRE alerts filtered by tactic."""
    response = client.get("/api/wazuh/mitre/alerts?tactic=TA0001")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    print("✅ test_mitre_alerts_with_tactic passed")


if __name__ == "__main__":
    test_mitre_stats()
    test_mitre_tactics()
    test_mitre_alerts()
    test_mitre_alerts_with_tactic()
    print("\n✅ All MITRE endpoint tests passed!")
