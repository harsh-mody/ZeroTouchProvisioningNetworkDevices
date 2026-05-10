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


def test_list_templates(auth_headers):
    """Test listing all templates"""
    response = client.get("/api/v1/templates", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    # Should have at least the builtin templates
    assert len(data) > 0


def test_list_templates_by_vendor(auth_headers):
    """Test filtering templates by vendor"""
    response = client.get(
        "/api/v1/templates?vendor=cisco_ios",
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    for template in data:
        assert template["vendor"] == "cisco_ios"


def test_get_template(auth_headers):
    """Test getting a specific template"""
    # First list templates to get an ID
    list_response = client.get("/api/v1/templates", headers=auth_headers)
    templates = list_response.json()
    assert len(templates) > 0

    template_id = templates[0]["id"]
    response = client.get(f"/api/v1/templates/{template_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == template_id
    assert "parameters_schema" in data


def test_template_has_schema(auth_headers):
    """Test that templates have valid parameter schemas"""
    response = client.get("/api/v1/templates", headers=auth_headers)
    templates = response.json()

    for template in templates:
        assert "parameters_schema" in template
        schema = template["parameters_schema"]
        assert schema["type"] == "object"
        assert "required" in schema
        assert "properties" in schema


def test_template_validation(auth_headers):
    """Test template parameter validation"""
    # Get a template
    list_response = client.get("/api/v1/templates", headers=auth_headers)
    templates = list_response.json()
    assert len(templates) > 0

    template = templates[0]
    template_id = template["id"]

    # Try to render with invalid parameters
    render_data = {
        "parameters": {}  # Empty parameters
    }
    response = client.post(
        f"/api/v1/templates/{template_id}/render",
        json=render_data,
        headers=auth_headers
    )
    # Should fail validation if template has required params
    if template["parameters_schema"]["required"]:
        assert response.status_code == 422


def test_cisco_ospf_template_exists(auth_headers):
    """Test that Cisco OSPF template is seeded"""
    response = client.get(
        "/api/v1/templates?vendor=cisco_ios",
        headers=auth_headers
    )
    templates = response.json()
    ospf_templates = [t for t in templates if "ospf" in t["slug"].lower()]
    assert len(ospf_templates) > 0


def test_template_count(auth_headers):
    """Test that all 49 templates are seeded"""
    response = client.get("/api/v1/templates", headers=auth_headers)
    templates = response.json()
    # Should have 49 templates (4 original + 10 Cisco/Fortinet + 10 Juniper/Palo + 25 new)
    assert len(templates) >= 49
