# ZTP Platform — Network Device Zero-Touch Provisioning

A complete web platform for managing and provisioning Cisco and Fortinet network devices with one-touch configuration deployment.

## Architecture

```
On-Premise Agent (Python)
  ├─ SNMP scanner + SSH fingerprint
  ├─ Device discovery
  └─ Config deployment via netmiko
         ↓
       HTTPS
         ↓
Backend API (Python FastAPI)
  ├─ Device management
  ├─ Template rendering (Jinja2)
  ├─ Job orchestration
  └─ PostgreSQL database
         ↓
Frontend Dashboard (React)
  ├─ Login
  ├─ Device management
  ├─ One-touch template apply
  └─ Live job monitoring
```

## Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL 16+
- Node.js 18+
- Docker (for database)

### 1. Start Database

```bash
docker-compose up -d db
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install fastapi uvicorn sqlalchemy asyncpg alembic pydantic pydantic-settings python-jose passlib jinja2 jsonschema python-multipart

# Run migrations
cd ..
source backend/.venv/bin/activate
cd backend
alembic upgrade head

# Seed builtin templates
python3 -c "
import asyncio
from app.database import AsyncSessionLocal
from app.seed.builtin_templates import seed_builtin_templates

async def seed():
    async with AsyncSessionLocal() as session:
        await seed_builtin_templates(session)

asyncio.run(seed())
"

# Start backend
uvicorn app.main:app --reload --port 8000
```

Backend will be available at `http://localhost:8000`
- Admin login: `admin@example.com` / `admin123`
- API docs: `http://localhost:8000/docs`

### 3. Frontend Setup

```bash
cd frontend

npm install
npm run dev
```

Frontend will be available at `http://localhost:5173`

### 4. Agent Setup

```bash
cd agent

# Install dependencies
pip install requests netmiko pysnmp paramiko click pydantic-settings

# Create .env file
cp .env.example .env
# Edit .env with backend URL and credentials

# Start agent
python3 -m ztp_agent.main
```

## Default Admin User

- Email: `admin@example.com`
- Password: `admin123`

Change this immediately in production.

## Built-in Templates (Phase 1)

4 templates are automatically seeded:
- Cisco IOS: Management Setup (mgmt interface, SSH, SNMP, NTP)
- Cisco IOS: BGP Setup (BGP routing between peers)
- Fortinet FortiOS: Management Setup
- Fortinet FortiOS: BGP Setup

## API Documentation

Once backend is running, visit `http://localhost:8000/docs` for interactive API docs.

### Key Endpoints

**Authentication**
- `POST /api/v1/auth/login` — Login with email/password
- `GET /api/v1/auth/me` — Current user info

**Devices**
- `GET /api/v1/devices` — List devices
- `GET /api/v1/devices/{id}` — Device details
- `PATCH /api/v1/devices/{id}` — Update device
- `DELETE /api/v1/devices/{id}` — Soft delete device

**Templates**
- `GET /api/v1/templates` — List templates
- `GET /api/v1/templates/{id}` — Template details
- `POST /api/v1/templates` — Create custom template
- `PUT /api/v1/templates/{id}` — Create new version

**Jobs**
- `GET /api/v1/jobs` — List jobs
- `GET /api/v1/jobs/{id}` — Job details
- `GET /api/v1/jobs/{id}/logs` — Job logs
- `POST /api/v1/jobs` — Create job (start provisioning)
- `POST /api/v1/jobs/{id}/cancel` — Cancel pending job

**Agent Gateway** (X-Agent-API-Key header)
- `POST /api/v1/agent/register` — Agent self-registration
- `POST /api/v1/agent/heartbeat` — Agent heartbeat
- `POST /api/v1/agent/devices/sync` — Device sync from agent
- `GET /api/v1/agent/jobs/pending` — Get pending jobs
- `POST /api/v1/agent/jobs/{id}/start` — Start job execution
- `POST /api/v1/agent/jobs/{id}/complete` — Report completion
- `POST /api/v1/agent/jobs/{id}/logs` — Append logs

## Project Structure

```
ztp-platform/
├── backend/          # FastAPI backend
│   ├── app/
│   │   ├── models/   # SQLAlchemy models
│   │   ├── schemas/  # Pydantic request/response models
│   │   ├── api/      # API routes
│   │   ├── services/ # Business logic
│   │   └── templates/# Jinja2 config templates
│   └── alembic/      # Database migrations
├── agent/            # On-premise agent
│   └── ztp_agent/
│       ├── discovery/# Device discovery
│       ├── executor/ # Config deployment
│       └── client/   # Backend client
├── frontend/         # React dashboard
│   └── src/
│       ├── api/      # API client
│       ├── pages/    # UI pages
│       └── components/# Reusable components
└── docker-compose.yml
```

## Development

### Backend Tests

```bash
cd backend
pytest
```

### Database Migrations

Create a new migration:
```bash
alembic revision --autogenerate -m "description"
alembic upgrade head
```

### Adding New Templates

1. Create `.j2` file in `backend/app/templates/{vendor}/`
2. Add to `backend/app/seed/builtin_templates.py`
3. Restart backend (seeding happens on startup)

## Next Steps (Phase 2)

- [ ] Credentials vault (encrypted SSH key storage)
- [ ] Multi-tenancy enforcement (row-level security)
- [ ] Role-based access control (RBAC)
- [ ] Email notifications
- [ ] Vendor API integration (Cisco DNA Center, Fortinet FNDN)
- [ ] Config backup and diff comparison
- [ ] Agent binary distribution (PyInstaller)
- [ ] WebSocket for push notifications (vs polling)

## License

Proprietary - for internal use only
