import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_login_success():
    """Test successful login with default admin credentials"""
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "admin123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_email():
    """Test login with invalid email"""
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "nonexistent@example.com", "password": "password123"}
    )
    assert response.status_code == 401


def test_login_invalid_password():
    """Test login with wrong password"""
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "wrongpassword"}
    )
    assert response.status_code == 401


def test_protected_route_without_token():
    """Test accessing protected route without token"""
    response = client.get("/api/v1/devices")
    assert response.status_code == 401


def test_protected_route_with_invalid_token():
    """Test accessing protected route with invalid token"""
    response = client.get(
        "/api/v1/devices",
        headers={"Authorization": "Bearer invalid.token.here"}
    )
    assert response.status_code == 401
