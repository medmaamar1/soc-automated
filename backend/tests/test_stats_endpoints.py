"""
test_stats_endpoints.py
-----------------------
Test Statistical Trends endpoints for the SOC Automated platform.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_get_trends_24h():
    """Test get trends endpoint with 24h default."""
    response = client.get("/api/stats/trends")
    assert response.status_code == 200
    data = response.json()
    assert "alerts" in data
    assert "severities" in data
    assert "top_rules" in data
    assert "agent_health" in data
    assert "time_range" in data
    print("✅ test_get_trends_24h passed")


def test_get_trends_1h():
    """Test get trends endpoint with 1h range."""
    response = client.get("/api/stats/trends?time_range=1h")
    assert response.status_code == 200
    data = response.json()
    assert data["alerts"]["time_range"] == "1h"
    print("✅ test_get_trends_1h passed")


def test_get_trends_7d():
    """Test get trends endpoint with 7d range."""
    response = client.get("/api/stats/trends?time_range=7d")
    assert response.status_code == 200
    data = response.json()
    assert data["alerts"]["time_range"] == "7d"
    print("✅ test_get_trends_7d passed")


def test_get_trends_30d():
    """Test get trends endpoint with 30d range."""
    response = client.get("/api/stats/trends?time_range=30d")
    assert response.status_code == 200
    data = response.json()
    assert data["alerts"]["time_range"] == "30d"
    print("✅ test_get_trends_30d passed")


def test_get_trends_90d():
    """Test get trends endpoint with 90d range."""
    response = client.get("/api/stats/trends?time_range=90d")
    assert response.status_code == 200
    data = response.json()
    assert data["alerts"]["time_range"] == "90d"
    print("✅ test_get_trends_90d passed")


def test_trends_data_structure():
    """Test trends data structure."""
    response = client.get("/api/stats/trends")
    assert response.status_code == 200
    data = response.json()
    
    assert "data" in data["alerts"]
    assert isinstance(data["alerts"]["data"], list)
    assert len(data["alerts"]["data"]) > 0
    assert "timestamp" in data["alerts"]["data"][0]
    assert "value" in data["alerts"]["data"][0]
    
    assert isinstance(data["severities"], list)
    assert len(data["severities"]) > 0
    assert "severity" in data["severities"][0]
    assert "color" in data["severities"][0]
    assert "data" in data["severities"][0]
    
    assert isinstance(data["top_rules"], list)
    assert "rule_id" in data["top_rules"][0]
    assert "description" in data["top_rules"][0]
    assert "count" in data["top_rules"][0]
    
    print("✅ test_trends_data_structure passed")


if __name__ == "__main__":
    test_get_trends_24h()
    test_get_trends_1h()
    test_get_trends_7d()
    test_get_trends_30d()
    test_get_trends_90d()
    test_trends_data_structure()
    print("\n✅ All stats endpoint tests passed!")
