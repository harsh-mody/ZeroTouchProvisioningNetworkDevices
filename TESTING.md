# ZTP Platform - Testing Guide

Comprehensive testing infrastructure for the ZTP Platform backend and frontend.

## Overview

- **Backend**: pytest + FastAPI TestClient
- **Frontend**: Vitest + React Testing Library
- **Total Test Cases**: 30+ unit and integration tests
- **Coverage**: API endpoints, template rendering, authentication, device management

## Backend Testing

### Setup

```bash
cd backend
pip install pytest pytest-asyncio pytest-cov
pytest --version
```

### Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_auth.py -v

# Run with coverage report
pytest --cov=app --cov-report=html

# Run tests in parallel
pytest -n auto
```

### Test Files

#### test_auth.py
- Login success/failure scenarios
- Token validation
- Protected route access

#### test_devices.py
- Create device (valid/invalid data)
- List all devices
- Retrieve specific device
- Delete device

#### test_templates.py
- List templates (all/by vendor)
- Get template details
- Schema validation
- Verify all 49 templates are seeded

#### test_jobs.py
- Create configuration jobs
- List jobs with pagination
- Retrieve job details
- Job status tracking

#### test_integration.py
- Complete authentication flow
- Multi-step device workflow
- Template discovery across 8 vendors
- Multi-vendor device management

#### test_template_service.py
- Template rendering with variables
- Jinja2 loops and conditionals
- Filter and default value handling
- Schema parameter validation

### Default Test Credentials

- Email: `admin@example.com`
- Password: `admin123`

## Frontend Testing

### Setup

```bash
cd frontend
npm install vitest @testing-library/react @testing-library/user-event
```

### Running Tests

```bash
# Run all tests
npm run test

# Watch mode
npm run test:watch

# Coverage report
npm run test:coverage
```

### Test Files

#### Layout.test.tsx
- Sidebar rendering
- Navigation items
- Logout functionality

#### client.test.ts
- Token injection in headers
- API URL configuration
- Error handling (401 Unauthorized)

## Continuous Integration

Recommended GitHub Actions / GitLab CI setup:

```yaml
test:
  stage: test
  script:
    - cd backend && pytest --cov=app
    - cd ../frontend && npm run test:ci
  coverage: '/TOTAL.*\s+(\d+%)$/'
```

## Test Coverage Goals

### Backend
- Authentication: 100%
- Device endpoints: 95%
- Template endpoints: 95%
- Job endpoints: 90%
- Services: 85%

### Frontend
- Components: 80%
- API client: 90%
- Utilities: 85%

## Test Vendors

All 8 vendors tested with comprehensive templates:

1. **Cisco IOS** - 5 templates
   - OSPF, BGP, VLAN, Static Routes, ACL

2. **Fortinet FortiOS** - 5 templates
   - OSPF, BGP, Static Routes, Firewall Policy, IPSec VPN

3. **Juniper JunOS** - 5 templates
   - OSPF, BGP, VLAN, Static Routes, Security Policy

4. **Palo Alto** - 4 templates
   - OSPF, BGP, Static Routes, Security Policy

5. **Arista EOS** - 5 templates
   - OSPF, BGP, VLAN, Static Routes, Access List

6. **Cumulus Linux** - 5 templates
   - OSPF, BGP, VLAN, Static Routes, Firewall Rules

7. **Extreme Networks** - 5 templates
   - OSPF, BGP, VLAN, Static Routes, Access Control

8. **HPE Aruba** - 5 templates
   - OSPF, BGP, VLAN, Static Routes, Spanning Tree

**Total: 49 templates across 8 vendors**

## Writing New Tests

### Backend Test Template

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

@pytest.fixture
def auth_headers():
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "admin123"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_new_endpoint(auth_headers):
    response = client.get("/api/v1/endpoint", headers=auth_headers)
    assert response.status_code == 200
```

### Frontend Test Template

```typescript
import { describe, it, expect, beforeEach } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MyComponent } from '../MyComponent'

describe('MyComponent', () => {
  beforeEach(() => {
    localStorage.clear()
  })

  it('should render', () => {
    render(<MyComponent />)
    expect(screen.getByText('Expected Text')).toBeInTheDocument()
  })
})
```

## Troubleshooting

### Backend Tests
- **Database errors**: Tests use in-memory SQLite, ensure no hardcoded DB URLs
- **Async errors**: Use `pytest-asyncio`, ensure `asyncio_mode = auto` in pytest.ini
- **Import errors**: Ensure `PYTHONPATH` includes the backend directory

### Frontend Tests
- **Module not found**: Check vitest config paths and aliases
- **Environment variables**: Mock `import.meta.env` appropriately
- **DOM not ready**: Use `waitFor` from testing library

## Performance

- Backend: ~2-3 seconds for full test suite
- Frontend: ~1-2 seconds for full test suite
- Total: ~4-5 seconds for full test suite

## Best Practices

1. **Keep tests isolated**: Each test should be independent
2. **Use fixtures**: Share setup code via pytest fixtures
3. **Test behavior, not implementation**: Focus on what the API does, not how
4. **Use meaningful assertions**: Make test failures clear and actionable
5. **Mock external dependencies**: Don't rely on external APIs/databases
6. **Test edge cases**: Include tests for error conditions
7. **Keep tests maintainable**: Refactor test code as you would production code
