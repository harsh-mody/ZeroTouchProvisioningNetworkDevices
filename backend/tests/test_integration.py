import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestAuthFlow:
    """Test complete authentication flow"""

    def test_login_and_access_protected_route(self):
        """Test login and accessing protected resource"""
        # Login
        login_response = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@example.com", "password": "admin123"}
        )
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]

        # Access protected route with token
        devices_response = client.get(
            "/api/v1/devices",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert devices_response.status_code == 200


class TestDeviceWorkflow:
    """Test complete device lifecycle"""

    def test_create_list_get_delete_device(self):
        """Test complete device workflow"""
        # Login
        login_response = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@example.com", "password": "admin123"}
        )
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Create device
        device_data = {
            "name": "Integration-Test-Device",
            "ip_address": "192.168.1.50",
            "device_type": "arista_eos",
            "username": "admin",
            "password": "password123",
        }
        create_response = client.post(
            "/api/v1/devices",
            json=device_data,
            headers=headers
        )
        assert create_response.status_code == 201
        device = create_response.json()
        device_id = device["id"]

        # List devices
        list_response = client.get("/api/v1/devices", headers=headers)
        assert list_response.status_code == 200
        devices = list_response.json()
        assert any(d["id"] == device_id for d in devices)

        # Get specific device
        get_response = client.get(f"/api/v1/devices/{device_id}", headers=headers)
        assert get_response.status_code == 200
        retrieved_device = get_response.json()
        assert retrieved_device["name"] == "Integration-Test-Device"

        # Delete device
        delete_response = client.delete(f"/api/v1/devices/{device_id}", headers=headers)
        assert delete_response.status_code == 204

        # Verify deletion
        get_deleted = client.get(f"/api/v1/devices/{device_id}", headers=headers)
        assert get_deleted.status_code == 404


class TestTemplateWorkflow:
    """Test template discovery and validation"""

    def test_discover_all_vendors(self):
        """Test that all vendor templates are available"""
        login_response = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@example.com", "password": "admin123"}
        )
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Get all templates
        response = client.get("/api/v1/templates", headers=headers)
        assert response.status_code == 200
        templates = response.json()

        # Check for templates from each vendor
        vendors = set(t["vendor"] for t in templates)
        expected_vendors = {
            "cisco_ios",
            "fortinet_fortios",
            "juniper_junos",
            "paloalto_panops",
            "arista_eos",
            "cumulus_linux",
            "extreme_exos",
            "hpe_aruba",
        }

        for vendor in expected_vendors:
            assert vendor in vendors, f"Missing templates for vendor: {vendor}"

    def test_filter_templates_by_vendor(self):
        """Test filtering templates by specific vendor"""
        login_response = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@example.com", "password": "admin123"}
        )
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        vendors = [
            "cisco_ios",
            "fortinet_fortios",
            "juniper_junos",
            "paloalto_panops",
            "arista_eos",
            "cumulus_linux",
            "extreme_exos",
            "hpe_aruba",
        ]

        for vendor in vendors:
            response = client.get(
                f"/api/v1/templates?vendor={vendor}",
                headers=headers
            )
            assert response.status_code == 200
            templates = response.json()
            # Each vendor should have at least some templates
            assert len(templates) > 0
            # All templates should match the vendor
            for template in templates:
                assert template["vendor"] == vendor


class TestMultiVendorDevices:
    """Test managing devices from different vendors"""

    def test_create_devices_from_different_vendors(self):
        """Test creating and managing devices from multiple vendors"""
        login_response = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@example.com", "password": "admin123"}
        )
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        vendors = [
            "cisco_ios",
            "fortinet_fortios",
            "juniper_junos",
            "paloalto_panops",
            "arista_eos",
            "cumulus_linux",
            "extreme_exos",
            "hpe_aruba",
        ]

        device_ids = []
        for idx, vendor in enumerate(vendors):
            device_data = {
                "name": f"Device-{vendor}",
                "ip_address": f"192.168.{idx + 1}.1",
                "device_type": vendor,
                "username": "admin",
                "password": "password123",
            }
            response = client.post(
                "/api/v1/devices",
                json=device_data,
                headers=headers
            )
            assert response.status_code == 201
            device_ids.append(response.json()["id"])

        # List all devices and verify
        list_response = client.get("/api/v1/devices", headers=headers)
        assert list_response.status_code == 200
        devices = list_response.json()
        assert len(devices) >= len(vendors)
