# ZTP Platform API Documentation

Complete API reference for the Zero-Touch Provisioning Platform.

## Base URL

- **Development**: `http://localhost:8000/api/v1`
- **Production**: `https://api.ztp.example.com/api/v1`

## Authentication

All endpoints (except login) require JWT bearer token authentication.

```
Authorization: Bearer <access_token>
```

## Authentication Endpoints

### Login
**POST** `/auth/login`

Request:
```json
{
  "email": "admin@example.com",
  "password": "admin123"
}
```

Response:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

## Device Endpoints

### List Devices
**GET** `/devices`

Query Parameters:
- `skip` (int): Number of records to skip (default: 0)
- `limit` (int): Number of records to return (default: 10)

Response:
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Router-01",
    "ip_address": "192.168.1.1",
    "device_type": "cisco_ios",
    "username": "admin",
    "created_at": "2026-05-10T10:30:00Z",
    "updated_at": "2026-05-10T10:30:00Z"
  }
]
```

### Create Device
**POST** `/devices`

Request:
```json
{
  "name": "Router-02",
  "ip_address": "192.168.1.2",
  "device_type": "fortinet_fortios",
  "username": "admin",
  "password": "password123"
}
```

Response: (201 Created)
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440001",
  "name": "Router-02",
  "ip_address": "192.168.1.2",
  "device_type": "fortinet_fortios"
}
```

### Get Device
**GET** `/devices/{device_id}`

Response: (200 OK)
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440001",
  "name": "Router-02",
  "ip_address": "192.168.1.2",
  "device_type": "fortinet_fortios",
  "username": "admin",
  "created_at": "2026-05-10T10:30:00Z"
}
```

### Delete Device
**DELETE** `/devices/{device_id}`

Response: (204 No Content)

## Template Endpoints

### List Templates
**GET** `/templates`

Query Parameters:
- `vendor` (str): Filter by vendor (e.g., "cisco_ios", "fortinet_fortios")
- `skip` (int): Number of records to skip
- `limit` (int): Number of records to return

Response:
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440100",
    "slug": "ospf_setup",
    "vendor": "cisco_ios",
    "name": "Cisco IOS OSPF Routing Setup",
    "description": "Configure OSPF routing on Cisco IOS",
    "parameters_schema": {
      "type": "object",
      "required": ["process_id", "router_id", "networks", "area"],
      "properties": {
        "process_id": {"type": "integer"},
        "router_id": {"type": "string", "format": "ipv4"}
      }
    },
    "is_builtin": true
  }
]
```

### Get Template
**GET** `/templates/{template_id}`

Response:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440100",
  "slug": "ospf_setup",
  "vendor": "cisco_ios",
  "name": "Cisco IOS OSPF Routing Setup",
  "description": "Configure OSPF routing on Cisco IOS",
  "template_body": "! Jinja2 template content",
  "parameters_schema": {...},
  "is_builtin": true
}
```

### Render Template
**POST** `/templates/{template_id}/render`

Request:
```json
{
  "parameters": {
    "process_id": 1,
    "router_id": "10.0.0.1",
    "networks": [
      {"prefix": "192.168.1.0", "mask": "255.255.255.0"}
    ],
    "area": 0
  }
}
```

Response:
```json
{
  "rendered_config": "! Router OSPF Configuration\nrouter ospf 1\n router-id 10.0.0.1\n ..."
}
```

## Job Endpoints

### List Jobs
**GET** `/jobs`

Query Parameters:
- `status` (str): Filter by status (pending, assigned, running, success, failed)
- `device_id` (str): Filter by device
- `skip` (int): Number of records to skip
- `limit` (int): Number of records to return

Response:
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440200",
    "device_id": "550e8400-e29b-41d4-a716-446655440001",
    "template_id": "550e8400-e29b-41d4-a716-446655440100",
    "status": "success",
    "rendered_config": "...",
    "created_at": "2026-05-10T10:30:00Z"
  }
]
```

### Create Job
**POST** `/jobs`

Request:
```json
{
  "device_id": "550e8400-e29b-41d4-a716-446655440001",
  "template_id": "550e8400-e29b-41d4-a716-446655440100",
  "parameters": {
    "process_id": 1,
    "router_id": "10.0.0.1",
    "networks": [{"prefix": "192.168.1.0", "mask": "255.255.255.0"}],
    "area": 0
  }
}
```

Response: (201 Created)
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440200",
  "device_id": "550e8400-e29b-41d4-a716-446655440001",
  "status": "pending",
  "created_at": "2026-05-10T10:30:00Z"
}
```

### Get Job
**GET** `/jobs/{job_id}`

Response:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440200",
  "device_id": "550e8400-e29b-41d4-a716-446655440001",
  "template_id": "550e8400-e29b-41d4-a716-446655440100",
  "status": "success",
  "rendered_config": "...",
  "execution_log": "Connection established...",
  "created_at": "2026-05-10T10:30:00Z",
  "completed_at": "2026-05-10T10:35:00Z"
}
```

## Supported Device Types (Vendors)

1. `cisco_ios` - Cisco IOS (5 templates)
2. `fortinet_fortios` - Fortinet FortiOS (5 templates)
3. `juniper_junos` - Juniper JunOS (5 templates)
4. `paloalto_panops` - Palo Alto Networks (4 templates)
5. `arista_eos` - Arista EOS (5 templates)
6. `cumulus_linux` - Cumulus Linux (5 templates)
7. `extreme_exos` - Extreme Networks ExtremeXOS (5 templates)
8. `hpe_aruba` - HPE Aruba (5 templates)

## Job Status Values

- `pending` - Job created, waiting to be assigned
- `assigned` - Job assigned to agent
- `running` - Configuration being applied
- `success` - Configuration applied successfully
- `failed` - Configuration application failed

## Error Responses

### 401 Unauthorized
```json
{
  "detail": "Not authenticated"
}
```

### 422 Unprocessable Entity
```json
{
  "detail": [
    {
      "loc": ["body", "ip_address"],
      "msg": "invalid ipv4 address",
      "type": "value_error"
    }
  ]
}
```

### 404 Not Found
```json
{
  "detail": "Device not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

## Rate Limiting

Currently not implemented. Future versions will include:
- 1000 requests per hour per user
- 10000 requests per day per user

## Pagination

All list endpoints support pagination:
- `skip`: Number of items to skip (default: 0)
- `limit`: Maximum items to return (default: 10, max: 100)

Example:
```
GET /devices?skip=20&limit=10
```

## Versioning

Current API version: `v1`

Future versions will be available at `/api/v2`, etc.
Existing endpoints in `/api/v1` will be maintained for backward compatibility.
