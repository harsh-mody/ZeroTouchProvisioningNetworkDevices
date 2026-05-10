# ZTP Platform - Packaging & Deployment Overview

This document explains how the ZTP Platform is packaged for cloud and on-premise deployment.

## Overview

The ZTP Platform is now fully containerized and ready for:
- **Cloud deployment** (Digital Ocean, AWS, Linode, etc.) via Docker Compose
- **On-premise agent** via Docker or native systemd service

```
┌──────────────────────────────┐
│   Cloud (docker-compose.yml) │
├──────────────────────────────┤
│  ✓ Frontend (nginx)          │
│  ✓ Backend (FastAPI)         │
│  ✓ Database (PostgreSQL)     │
│  ✓ Auto migrations & seeding │
└──────────────────────────────┘
          ↑ HTTPS ↑
┌──────────────────────────────┐
│  On-Premise Agent            │
├──────────────────────────────┤
│  ✓ Docker container          │
│  ✓ Systemd service (bash)    │
│  ✓ Auto-registration         │
│  ✓ Local SNMP/SSH discovery  │
└──────────────────────────────┘
```

---

## Files & Structure

### New Files Created

```
ztp-platform/
├── Dockerfiles
│   ├── backend/Dockerfile           Build FastAPI backend
│   ├── frontend/Dockerfile          Build React frontend + nginx
│   └── agent/Dockerfile             Build discovery agent
│
├── Docker Compose
│   ├── docker-compose.yml           Dev: DB only (existing)
│   ├── docker-compose.cloud.yml     Production: Full stack
│   └── docker-compose.agent.yml     On-prem: Agent only
│
├── Deployment
│   ├── deploy/entrypoint.sh         Backend startup (migrations + seed)
│   ├── deploy/nginx.conf            Frontend nginx config (proxy to backend)
│   └── agent/install-agent.sh       Linux install script (systemd)
│
├── Configuration Templates
│   ├── .env.cloud.example           Cloud deployment env vars
│   └── agent/.env.example           Agent env vars (updated)
│
└── Documentation
    ├── DEPLOYMENT.md                Full deployment guide
    ├── CLOUD_QUICKSTART.md          Quick start for cloud
    └── PACKAGING.md                 This file
```

### Modified Files

```
frontend/src/api/client.ts
  └─ Changed: import.meta.env.VITE_API_URL || '/api/v1'
     Reason: Use relative URLs in production, env vars in dev

backend/app/config.py
  └─ Added: cors_origins: list[str] = ["*"]
     Reason: Make CORS configurable per environment

backend/app/main.py
  └─ Changed: settings.cors_origins instead of hardcoded ["*"]
     Reason: Use config value for CORS middleware

agent/ztp_agent/config.py
  └─ Added: ssl_verify: bool = True
     Reason: Configurable SSL verification for HTTPS agents

agent/ztp_agent/client/backend_client.py
  └─ Changed: settings.ssl_verify instead of hardcoded False
     Reason: Production-ready SSL verification
```

---

## Containerization Details

### Backend Container (`backend/Dockerfile`)

- **Base image**: `python:3.11-slim` (minimal footprint)
- **Entrypoint**: `/app/entrypoint.sh` (runs migrations + seed + uvicorn)
- **Port**: 8000
- **Startup sequence**:
  1. `alembic upgrade head` — Apply database migrations
  2. `python -m app.seed.builtin_templates` — Seed 4 builtin templates (idempotent)
  3. `uvicorn app.main:app --host 0.0.0.0 --port 8000` — Start API server

**Why entrypoint.sh?**  
The backend needs to run migrations and seed data before starting. This is automated in the container so no manual steps are needed on deployment.

### Frontend Container (`frontend/Dockerfile`)

- **Build stage**: `node:20-alpine` compiles React with `npm run build`
- **Runtime stage**: `nginx:alpine` serves static files + proxies API
- **Port**: 80
- **Assets**: Served from `/usr/share/nginx/html` (built React dist)
- **API proxy**: `/api/*` → `http://backend:8000`

**Why two-stage?**  
Reduces final image size (670MB → 40MB) by removing Node.js and build artifacts from the runtime container.

### Agent Container (`agent/Dockerfile`)

- **Base image**: `python:3.11-slim` + `openssh-client`, `snmp`
- **Port**: No exposed port (uses network_mode: host)
- **Entry**: `python -m ztp_agent.main`
- **Configuration**: Environment variables (ZTP_* prefix)

**Why network_mode: host?**  
Agents must reach local network devices via SNMP/SSH. Docker's default bridge network can't reach the local LAN—`network_mode: host` gives the container direct access to the host's network.

---

## Environment Configuration

### Cloud Deployment (`.env.cloud`)

```bash
# Database
DB_NAME=ztp
DB_USER=ztp
DB_PASSWORD=<strong-random-password>

# Backend
SECRET_KEY=<generated-secret-for-jwt>
CORS_ORIGINS=["https://ztp.example.com"]  # or ["*"] for dev
DEBUG=false

# Frontend
PORT=80  # or 8000 if behind reverse proxy
```

**Example generation:**
```bash
DB_PASSWORD=$(openssl rand -base64 32)
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
```

### Agent Deployment (`.env`)

```bash
ZTP_BACKEND_URL=https://your-cloud-server.com
ZTP_API_KEY=<obtained-from-dashboard>
ZTP_AGENT_NAME=on-prem-agent-1
ZTP_SUBNET_CIDR=10.0.0.0/24
ZTP_SSH_USERNAME=admin
ZTP_SSH_PASSWORD=admin
ZTP_SNMP_COMMUNITY=public
ZTP_SSL_VERIFY=true
```

---

## Deployment Workflows

### 1. Cloud Deployment

```bash
cd ztp-platform

# Prepare environment
cp .env.cloud.example .env.cloud
nano .env.cloud  # Update secrets

# Build & start (runs migrations automatically)
docker-compose -f docker-compose.cloud.yml build
docker-compose -f docker-compose.cloud.yml up -d

# Verify
docker-compose -f docker-compose.cloud.yml ps
curl http://localhost/api/v1/health
```

Services:
- **db** → PostgreSQL on :5432 (internal)
- **backend** → FastAPI on :8000 (internal)
- **frontend** → Nginx on :80 (external)

### 2. Agent Deployment (Docker)

```bash
cd ztp-platform

# Prepare environment
cp agent/.env.example agent/.env
nano agent/.env  # Set ZTP_BACKEND_URL, ZTP_API_KEY

# Start agent
docker-compose -f docker-compose.agent.yml up -d

# Monitor
docker-compose -f docker-compose.agent.yml logs -f
```

### 3. Agent Deployment (Systemd)

```bash
cd ztp-platform

# Automated install
sudo bash agent/install-agent.sh

# Follow prompts to configure ZTP_BACKEND_URL, API key, etc.

# Start service
sudo systemctl start ztp-agent
sudo systemctl enable ztp-agent

# Monitor
sudo journalctl -u ztp-agent -f
```

---

## Key Features

✅ **Automatic migrations** — No manual `alembic upgrade head` needed  
✅ **Automatic seeding** — Builtin templates created on first start  
✅ **Health checks** — Containers report status (Docker Compose monitors them)  
✅ **Resource limits** — Configurable in docker-compose (optional)  
✅ **Logging** — All services log to Docker/systemd for easy debugging  
✅ **Network isolation** — Frontend ↔ Backend via internal Docker network  
✅ **Production-ready** — SSL verification enabled by default  

---

## Common Operations

### Restart services
```bash
docker-compose -f docker-compose.cloud.yml restart
```

### View logs
```bash
docker-compose -f docker-compose.cloud.yml logs -f backend
docker-compose -f docker-compose.cloud.yml logs -f frontend
```

### Execute commands in container
```bash
# Access database
docker-compose -f docker-compose.cloud.yml exec db psql -U ztp ztp

# Restart migrations
docker-compose -f docker-compose.cloud.yml exec backend alembic downgrade -1
docker-compose -f docker-compose.cloud.yml exec backend alembic upgrade head
```

### Upgrade to new version
```bash
git pull
docker-compose -f docker-compose.cloud.yml build
docker-compose -f docker-compose.cloud.yml down
docker-compose -f docker-compose.cloud.yml up -d
```

---

## Performance Considerations

| Component | Memory | CPU | Storage |
|-----------|--------|-----|---------|
| Frontend (nginx) | 20MB | 0.1 | 100MB |
| Backend (uvicorn) | 200MB | 1 | 50MB |
| Database | 500MB | 0.5 | 1GB+ |
| Agent | 100MB | 0.2 | 20MB |

**Minimum cloud droplet**: 2GB RAM, 20GB storage  
**Recommended**: 4GB RAM, 40GB storage for production  

---

## Scaling

### Multiple agents
Just run multiple `docker-compose -f docker-compose.agent.yml` with different `.env` files on different networks.

### Multiple cloud instances
Place Nginx load balancer in front and use shared PostgreSQL database.

### Database replication
Set up PostgreSQL streaming replication for high availability.

---

## Security Notes

- [ ] Secrets are environment variables (never hardcoded)
- [ ] SSL verification enabled by default (`ZTP_SSL_VERIFY=true`)
- [ ] CORS restricted to specific domains in production
- [ ] Database credentials stored in `.env.cloud` (excluded from git)
- [ ] Debug mode disabled in production

---

## Troubleshooting

**Port already in use**
```bash
# Find process using port 80
lsof -i :80
# Change PORT in .env.cloud
```

**Database won't start**
```bash
# Check logs
docker-compose -f docker-compose.cloud.yml logs db
# Reset volume
docker volume rm ztp-platform_pgdata
docker-compose -f docker-compose.cloud.yml up -d db
```

**Agent can't reach backend**
```bash
# Check ZTP_BACKEND_URL is correct and accessible
curl https://your-server/api/v1/health -k
# Verify firewall allows traffic
```

---

## Next Steps

1. Follow [CLOUD_QUICKSTART.md](./CLOUD_QUICKSTART.md) for immediate deployment
2. Read [DEPLOYMENT.md](./DEPLOYMENT.md) for advanced configuration
3. Deploy agent on-premise using Docker or `install-agent.sh`
4. Test device discovery and template application
