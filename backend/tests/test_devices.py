import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


@pytest.fixture
def auth_token():
    """Get auth token for testing"""
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "admin123"}
    )
    return response.json()["access_token"]


@pytest.fixture
def auth_headers(auth_token):
    """Get auth headers for testing"""
    return {"Authorization": f"Bearer {auth_token}"}


def test_list_devices_empty(auth_headers):
    """Test listing devices when none exist"""
    response = client.get("/api/v1/devices", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_create_device(auth_headers):
    """Test creating a device"""
    device_data = {
        "name": "Router-01",
        "ip_address": "192.168.1.1",
        "device_type": "cisco_ios",
        "username": "admin",
        "password": "password123",
    }
    response = client.post(
        "/api/v1/devices",
        json=device_data,
        headers=auth_headers
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Router-01"
    assert data["ip_address"] == "192.168.1.1"
    assert "id" in data


def test_create_device_invalid_ip(auth_headers):
    """Test creating device with invalid IP"""
    device_data = {
        "name": "Router-01",
        "ip_address": "invalid.ip",
        "device_type": "cisco_ios",
        "username": "admin",
        "password": "password123",
    }
    response = client.post(
        "/api/v1/devices",
        json=device_data,
        headers=auth_headers
    )
    assert response.status_code == 422


def test_get_device(auth_headers):
    """Test getting a specific device"""
    # First create a device
    device_data = {
        "name": "Router-02",
        "ip_address": "192.168.1.2",
        "device_type": "fortinet_fortios",
        "username": "admin",
        "password": "password123",
    }
    create_response = client.post(
        "/api/v1/devices",
        json=device_data,
        headers=auth_headers
    )
    device_id = create_response.json()["id"]

    # Then get the device
    response = client.get(f"/api/v1/devices/{device_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Router-02"


def test_delete_device(auth_headers):
    """Test deleting a device"""
    # Create a device first
    device_data = {
        "name": "Router-03",
        "ip_address": "192.168.1.3",
        "device_type": "juniper_junos",
        "username": "admin",
        "password": "password123",
    }
    create_response = client.post(
        "/api/v1/devices",
        json=device_data,
        headers=auth_headers
    )
    device_id = create_response.json()["id"]

    # Delete the device
    response = client.delete(f"/api/v1/devices/{device_id}", headers=auth_headers)
    assert response.status_code == 204

    # Verify it's deleted
    get_response = client.get(f"/api/v1/devices/{device_id}", headers=auth_headers)
    assert get_response.status_code == 404
