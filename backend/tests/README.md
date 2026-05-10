# Backend Tests

Comprehensive test suite for the ZTP Platform backend API.

## Test Coverage

### test_auth.py
- Login authentication (success, invalid email, invalid password)
- Protected route access (without token, with invalid token)
- JWT token validation

### test_devices.py
- List devices (empty and with data)
- Create device with valid/invalid parameters
- Retrieve specific device
- Delete device
- Device validation

### test_templates.py
- List all templates
- Filter templates by vendor
- Get specific template details
- Template schema validation
- Parameter validation
- Verify all 49 templates are seeded
- Test templates from all 8 vendors

### test_jobs.py
- List jobs with pagination
- Create configuration jobs
- Get specific job details
- Job status tracking
- Valid job status values

### test_integration.py
- Complete authentication flow
- Device lifecycle (create, list, get, delete)
- Template discovery across all vendors
- Multi-vendor device management
- Filter templates by vendor for each vendor

## Running Tests

### Run all tests
```bash
pytest
```

### Run specific test file
```bash
pytest tests/test_auth.py -v
```

### Run specific test class
```bash
pytest tests/test_integration.py::TestAuthFlow -v
```

### Run specific test
```bash
pytest tests/test_auth.py::test_login_success -v
```

### Run with coverage
```bash
pytest --cov=app tests/
```

### Run tests in parallel
```bash
pytest -n auto
```

## Test Database

Tests use in-memory SQLite database (`:memory:`) for speed and isolation. Each test session gets a fresh database.

## Test Data

Default admin user for testing:
- Email: `admin@example.com`
- Password: `admin123`

Test devices use various vendor types:
- Cisco IOS
- Fortinet FortiOS
- Juniper JunOS
- Palo Alto
- Arista EOS
- Cumulus Linux
- Extreme Networks
- HPE Aruba

## Supported Vendors (8 total)

All 49 configuration templates are tested:
- Cisco IOS: 5 templates
- Fortinet FortiOS: 5 templates
- Juniper JunOS: 5 templates
- Palo Alto: 4 templates
- Arista EOS: 5 templates
- Cumulus Linux: 5 templates
- Extreme Networks: 5 templates
- HPE Aruba: 5 templates

Plus 4 original management + BGP templates = 49 total
