"""
test_logs_endpoints.py
----------------------
Test Log Explorer endpoints for the SOC Automated platform.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_get_logs():
    """Test get logs endpoint."""
    response = client.get("/api/logs")
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert "total" in data
    assert isinstance(data["data"], list)
    print("✅ test_get_logs passed")


def test_get_logs_with_filters():
    """Test get logs with filters."""
    response = client.get("/api/logs?limit=10&search=error&severity=high")
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert isinstance(data["data"], list)
    print("✅ test_get_logs_with_filters passed")


def test_get_logs_stats():
    """Test logs statistics endpoint."""
    response = client.get("/api/logs/stats")
    assert response.status_code == 200
    data = response.json()
    assert "by_source" in data
    assert "by_severity" in data
    assert "by_agent" in data
    print("✅ test_get_logs_stats passed")


def test_get_logs_stats_with_timerange():
    """Test logs statistics with time range."""
    response = client.get("/api/logs/stats?range=7d")
    assert response.status_code == 200
    data = response.json()
    assert "by_source" in data
    print("✅ test_get_logs_stats_with_timerange passed")


if __name__ == "__main__":
    test_get_logs()
    test_get_logs_with_filters()
    test_get_logs_stats()
    test_get_logs_stats_with_timerange()
    print("\n✅ All logs endpoint tests passed!")
