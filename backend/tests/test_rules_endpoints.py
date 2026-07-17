"""
test_rules_endpoints.py
-----------------------
Test Rule Tester endpoints for the SOC Automated platform.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_get_rules():
    """Test get all rules endpoint."""
    response = client.get("/api/wazuh/rules")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    print("✅ test_get_rules passed")


def test_get_rules_with_group():
    """Test get rules filtered by group."""
    response = client.get("/api/wazuh/rules?group=syslog")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    print("✅ test_get_rules_with_group passed")


def test_get_rule_info():
    """Test get rule info endpoint."""
    response = client.get("/api/wazuh/rules/info")
    assert response.status_code == 200
    data = response.json()
    assert "enabled_rules" in data
    assert "disabled_rules" in data
    assert "custom_rules" in data
    print("✅ test_get_rule_info passed")


def test_test_rule():
    """Test rule testing endpoint."""
    test_log = '{"timestamp":"2026-04-13T10:00:00","program":"sshd","message":"Failed password for invalid user admin from 192.168.1.100 port 22"}'
    response = client.post("/api/wazuh/rules/test", json={"log": test_log})
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    print("✅ test_test_rule passed")


def test_test_rule_empty_log():
    """Test rule testing with empty log."""
    response = client.post("/api/wazuh/rules/test", json={"log": ""})
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    print("✅ test_test_rule_empty_log passed")


if __name__ == "__main__":
    test_get_rules()
    test_get_rules_with_group()
    test_get_rule_info()
    test_test_rule()
    test_test_rule_empty_log()
    print("\n✅ All rules endpoint tests passed!")
