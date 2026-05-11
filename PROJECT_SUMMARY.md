# ZTP Platform - Zero-Touch Provisioning System
## Project Summary & Setup Guide

---

## 📋 Project Overview

A production-ready **Zero-Touch Provisioning (ZTP)** platform for automated network device configuration management. Supports multi-vendor network equipment (Cisco, Juniper, Arista, Palo Alto, Fortinet, etc.) with agent-based SSH provisioning.

### Key Features
- ✅ **44+ Pre-built Config Templates** across 8 vendors
- ✅ **Agent-Based SSH Delivery** with encrypted credentials
- ✅ **Device Auto-Discovery** via SNMP/SSH probing
- ✅ **Multi-Tenant Architecture** with role-based access
- ✅ **Encrypted Credential Storage** (Fernet symmetric encryption)
- ✅ **Job Execution & Logging** with real-time tracking
- ✅ **RESTful API** for full automation

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│          FastAPI Backend (Async)                │
├─────────────────────────────────────────────────┤
│ • Authentication (JWT)                          │
│ • Multi-tenant support                          │
│ • SQLAlchemy ORM + SQLite/PostgreSQL            │
├─────────────────────────────────────────────────┤
│ Agent Gateway API                               │
│ • Device discovery endpoints                    │
│ • Job polling & execution                       │
│ • Credential management                         │
├─────────────────────────────────────────────────┤
│ SSH Executor (Netmiko-based)                    │
│ • Async I/O with thread pool                    │
│ • Exponential backoff retry (3x)                │
│ • Config backup & verification                  │
└─────────────────────────────────────────────────┘
         ↓
  ┌──────────────────┐
  │ Network Devices  │
  │ (Cisco, Juniper) │
  └──────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites
```bash
# Python 3.10+
python3 --version

# Git
git clone https://gitlab.com/krish31595/zip-networkdevicesetup.git
cd zip-networkdevicesetup/backend
```

### 1. Setup Virtual Environment
```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt  # If exists, or:
pip install fastapi uvicorn sqlalchemy aiosqlite pydantic cryptography netmiko paramiko
```

### 2. Configure Environment
```bash
# Copy .env.example to .env (if exists)
cp .env.example .env

# Update .env with:
database_url=sqlite+aiosqlite:///./ztp.db
secret_key=your-secret-key-here
algorithm=HS256
access_token_expire_minutes=60
debug=true
encryption_key=<generated-fernet-key>  # See step 3
```

### 3. Generate Encryption Key
```bash
python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# Copy output to encryption_key in .env
```

### 4. Initialize Database
```bash
# Create database tables
python3 -c "import asyncio; from app.database import AsyncSessionLocal, engine; from app.models.base import Base; asyncio.run(Base.metadata.create_all(engine))"

# Seed admin user
python3 -c "import asyncio; from app.seed.admin_user import seed_admin_user; asyncio.run(seed_admin_user())"

# Seed 44 templates
source .venv/bin/activate
python3 -c "import asyncio; from app.database import AsyncSessionLocal; from app.seed.builtin_templates import seed_builtin_templates; asyncio.run(seed_builtin_templates(AsyncSessionLocal()))"
```

### 5. Start Backend Server
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Server will be available at: `http://localhost:8000`

---

## 🔐 Default Admin Credentials
```
Email: admin@example.com
Password: admin123
Tenant: 00000000-0000-0000-0000-000000000000
```

---

## 📡 API Usage Examples

### 1. Login & Get Token
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"admin123"}'

# Response:
# {"access_token": "eyJ...", "token_type": "bearer"}
```

### 2. List Available Templates
```bash
TOKEN="your-token-here"
curl http://localhost:8000/api/v1/templates \
  -H "Authorization: Bearer $TOKEN" | jq '.[] | {name, vendor}'
```

### 3. Create Agent with SSH Config
```bash
curl -X POST http://localhost:8000/api/v1/agents \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "lab-agent-1",
    "subnet_cidr": "192.168.1.0/24",
    "ssh_username": "admin",
    "ssh_password": "admin123",
    "ssh_port": 22,
    "supported_protocols": ["ssh"]
  }'
```

### 4. Register Device
```bash
curl -X POST http://localhost:8000/api/v1/devices \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "ip_address": "192.168.1.10",
    "hostname": "router-1",
    "vendor": "cisco_ios",
    "model": "ISR4451-X"
  }'
```

### 5. Create Device Credentials
```bash
DEVICE_ID="device-uuid-here"
curl -X POST http://localhost:8000/api/v1/devices/$DEVICE_ID/credentials \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "credential_type": "ssh",
    "description": "Default SSH creds",
    "is_primary": true,
    "ssh_data": {
      "ssh_username": "admin",
      "ssh_password": "Cisco123!",
      "ssh_port": "22"
    }
  }'
```

### 6. Create Job (Apply Template)
```bash
curl -X POST http://localhost:8000/api/v1/jobs \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "device-uuid",
    "template_id": "template-uuid",
    "parameters": {
      "mgmt_interface": "GigabitEthernet0/0",
      "mgmt_ip": "192.168.1.10",
      "mgmt_mask": "255.255.255.0",
      "ntp_server": "8.8.8.8",
      "snmp_community": "public"
    }
  }'
```

---

## 🔄 Zero-Touch Provisioning Workflow

### Fresh Device Out-of-Box:
1. Device boots with DHCP
2. Device discovers agent via DHCP Option 67 (or manual registration)
3. Agent probes device via SNMP to detect vendor type
4. Agent auto-creates device record in platform
5. Admin selects template and creates job
6. Agent polls for pending jobs
7. Agent connects via SSH with stored credentials
8. Agent executes CLI commands from rendered template
9. Agent verifies config was applied
10. Job status updates to "completed"

### Example Automation:
```bash
# 1. Discover devices in subnet
curl -X POST http://localhost:8000/api/v1/discovery/scan \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"subnet": "192.168.1.0/24"}'

# 2. Register discovered devices (auto-created)

# 3. Apply template to all Cisco devices
for DEVICE_ID in $(curl http://localhost:8000/api/v1/devices?vendor=cisco_ios \
  -H "Authorization: Bearer $TOKEN" | jq -r '.[] | .id'); do
  curl -X POST http://localhost:8000/api/v1/jobs \
    -H "Authorization: Bearer $TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"device_id\": \"$DEVICE_ID\", \"template_id\": \"template-id\"}"
done
```

---

## 📊 Database Schema

### Key Tables:
- **users** - Admin accounts with tenant isolation
- **agents** - Provisioning agents with SSH config
- **devices** - Network devices to be provisioned
- **device_credentials** - Encrypted per-device credentials (SSH/SNMP/API)
- **config_templates** - 44+ pre-built Jinja2 templates
- **jobs** - Configuration jobs with status tracking
- **job_logs** - Execution logs per job

---

## 🔒 Security Features

- **Encrypted Credentials**: Fernet symmetric encryption for SSH passwords, API keys
- **JWT Authentication**: Token-based API access with expiration
- **Multi-Tenant Isolation**: Strict tenant_id filtering on all queries
- **No Default Passwords in Code**: Admin credentials hashed with bcrypt
- **SQLAlchemy ORM**: Protection against SQL injection
- **CORS Configured**: Restricted origin headers

---

## 📦 Project Structure
```
ztp-platform/
├── backend/
│   ├── app/
│   │   ├── api/v1/              # API endpoints
│   │   ├── models/              # SQLAlchemy ORM models
│   │   ├── schemas/             # Pydantic request/response schemas
│   │   ├── services/            # Business logic (SSH executor, discovery, etc)
│   │   ├── seed/                # Database seeding (templates, admin)
│   │   ├── utils/               # Crypto, auth helpers
│   │   ├── config.py            # Settings/environment config
│   │   ├── database.py          # SQLAlchemy engine/session
│   │   ├── dependencies.py      # Auth dependencies
│   │   └── main.py              # FastAPI app setup
│   ├── .env                     # Environment variables (git-ignored)
│   ├── requirements.txt         # Python dependencies
│   └── ztp.db                   # SQLite database (dev only)
└── README.md
```

---

## 🛠️ Development Commands

```bash
# Start dev server with auto-reload
uvicorn app.main:app --reload

# Run tests
pytest

# Format code
black app/

# Lint
flake8 app/

# Type checking
mypy app/
```

---

## 📈 Supported Device Vendors (44 Templates)

- **Cisco IOS** (7 templates): Management, BGP, OSPF, VLAN, ACL, DHCP, Static Routes
- **Fortinet FortiOS** (7): Management, BGP, OSPF, VLAN, Firewall, IPSec VPN, Static Routes
- **Juniper JunOS** (5): OSPF, BGP, VLAN, Security Policy, Static Routes
- **Palo Alto PAN-OS** (5): OSPF, BGP, Static Routes, Security Policy, IPSec VPN
- **Arista EOS** (5): OSPF, BGP, VLAN, Access List, Static Routes
- **Cumulus Linux** (5): OSPF, BGP, VLAN, Firewall, Static Routes
- **Extreme Networks** (5): OSPF, BGP, VLAN, Access Control, Static Routes
- **HPE Aruba** (5): OSPF, BGP, VLAN, Spanning Tree, Static Routes

---

## 🚨 Troubleshooting

### "ModuleNotFoundError: No module named 'sqlalchemy'"
```bash
source .venv/bin/activate
pip install -r requirements.txt
```

### "Connection refused" on localhost:8000
```bash
# Check if server is running
lsof -i :8000

# Restart server
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### SSH Connection Timeout
- Verify device IP is reachable: `ping 192.168.1.10`
- Verify SSH is enabled on device
- Check credentials in device_credentials table
- Increase timeout in ssh_executor.py (default 30s)

### Templates Not Showing
```bash
# Re-seed templates
source .venv/bin/activate
python3 -c "import asyncio; from app.database import AsyncSessionLocal; from app.seed.builtin_templates import seed_builtin_templates; asyncio.run(seed_builtin_templates(AsyncSessionLocal()))"
```

---

## 📚 API Documentation

Full Swagger UI available at: `http://localhost:8000/docs`
ReDoc available at: `http://localhost:8000/redoc`

---

## 🔗 GitLab Repository

```bash
git clone https://gitlab.com/krish31595/zip-networkdevicesetup.git
cd zip-networkdevicesetup/backend

# Check recent commits
git log --oneline -10

# Latest features:
# 68e9775 - Device credentials model & API
# 6f0755f - SSH executor improvements + device discovery  
# 91b5497 - SSH CLI command executor
# 1548305 - Enhanced job poller
# 245c58c - Agent SSH config & management API
```

---

## 📞 Support & Next Steps

1. **Clone & Setup**: Follow "Quick Start" section above
2. **Test API**: Use Swagger UI at `/docs`
3. **Create Agent**: Register an agent with SSH credentials
4. **Discover Devices**: Scan subnet or manually register devices
5. **Apply Templates**: Create jobs to apply configs
6. **Monitor Execution**: Check job status and logs

For issues, check logs at: `backend/ztp.db` (inspect with sqlite3)

---

**Happy Provisioning! 🚀**
