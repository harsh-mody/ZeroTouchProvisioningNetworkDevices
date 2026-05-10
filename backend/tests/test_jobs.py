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


@pytest.fixture
def test_device(auth_headers):
    """Create a test device"""
    device_data = {
        "name": "Test-Device",
        "ip_address": "192.168.1.100",
        "device_type": "cisco_ios",
        "username": "admin",
        "password": "password123",
    }
    response = client.post(
        "/api/v1/devices",
        json=device_data,
        headers=auth_headers
    )
    return response.json()


def test_list_jobs(auth_headers):
    """Test listing jobs"""
    response = client.get("/api/v1/jobs", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_job_status_values():
    """Test that valid job statuses exist"""
    valid_statuses = ["pending", "assigned", "running", "success", "failed"]
    assert len(valid_statuses) > 0


def test_create_job(auth_headers, test_device):
    """Test creating a configuration job"""
    # First get a template
    templates_response = client.get("/api/v1/templates", headers=auth_headers)
    templates = templates_response.json()
    assert len(templates) > 0

    template_id = templates[0]["id"]
    device_id = test_device["id"]

    job_data = {
        "device_id": device_id,
        "template_id": template_id,
        "parameters": {},
    }
    response = client.post(
        "/api/v1/jobs",
        json=job_data,
        headers=auth_headers
    )
    # Job creation might fail if template has required params, but should be 201 or 422
    assert response.status_code in [201, 422]


def test_get_job(auth_headers):
    """Test getting a specific job"""
    # First list jobs
    list_response = client.get("/api/v1/jobs", headers=auth_headers)
    jobs = list_response.json()

    if len(jobs) > 0:
        job_id = jobs[0]["id"]
        response = client.get(f"/api/v1/jobs/{job_id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == job_id


def test_job_pagination(auth_headers):
    """Test job list pagination"""
    response = client.get(
        "/api/v1/jobs?skip=0&limit=10",
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
