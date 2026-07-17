"""
test_users_endpoints.py
-----------------------
Test User Management endpoints for the SOC Automated platform.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_get_users():
    """Test get all users endpoint."""
    response = client.get("/api/users")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert "id" in data[0]
    assert "username" in data[0]
    print("✅ test_get_users passed")


def test_get_users_stats():
    """Test users statistics endpoint."""
    response = client.get("/api/users/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_users" in data
    assert "by_role" in data
    print("✅ test_get_users_stats passed")


def test_create_user():
    """Test create user endpoint."""
    new_user = {
        "username": "testuser",
        "email": "testuser@soc.local",
        "password": "TestPass123!",
        "role": "analyst",
        "full_name": "Test User"
    }
    response = client.post("/api/users", json=new_user)
    assert response.status_code in [200, 201]
    data = response.json()
    assert data.get("username") == "testuser"
    print("✅ test_create_user passed")


def test_update_user():
    """Test update user endpoint."""
    update_data = {
        "email": "updated@soc.local",
        "role": "admin",
        "full_name": "Updated Name"
    }
    response = client.put("/api/users/1", json=update_data)
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    print("✅ test_update_user passed")


def test_delete_user():
    """Test delete user endpoint."""
    response = client.delete("/api/users/999")
    assert response.status_code == 200
    data = response.json()
    assert "success" in data
    print("✅ test_delete_user passed")


if __name__ == "__main__":
    test_get_users()
    test_get_users_stats()
    test_create_user()
    test_update_user()
    test_delete_user()
    print("\n✅ All users endpoint tests passed!")
