# ZTP Platform Deployment Guide

This guide covers deploying the ZTP Platform to the cloud (management stack) and setting up on-premise agents.

## Architecture Overview

```
Cloud (Digital Ocean, AWS, etc.)
┌─────────────────────────────────────┐
│  Nginx :80                          │
│  ├─ /           → Frontend          │
│  ├─ /api        → Backend :8000     │
│  Backend                            │
│  ├─ uvicorn :8000                   │
│  └─ PostgreSQL :5432                │
└─────────────────────────────────────┘
         ↑ HTTPS ↑
On-Premise Network
┌─────────────────────────────────────┐
│  ZTP Agent                          │
│  ├─ Docker: docker-compose.agent.yml│
│  └─ Linux: systemd service          │
│  ZTP_BACKEND_URL=https://cloud...   │
│       ↓                             │
│  Local Network Devices              │
│  (Cisco, Fortinet via SSH/SNMP)    │
└─────────────────────────────────────┘
```

---

## Cloud Deployment (Digital Ocean / AWS / Linode)

### Prerequisites

- Docker and Docker Compose installed
- Ubuntu 22.04 LTS (or compatible)
- 2GB+ RAM, 20GB+ storage
- Port 80 and 443 open (configure firewall)
- Domain name (for HTTPS in production)

### Quick Start

1. **Clone the repository**
   ```bash
   git clone <your-repo-url> ztp-platform
   cd ztp-platform
   ```

2. **Create cloud configuration file**
   ```bash
   cp .env.cloud.example .env.cloud
   ```

3. **Edit `.env.cloud` with production values**
   ```bash
   nano .env.cloud
   ```

   Key settings:
   - `DB_PASSWORD`: Strong random password (generate: `openssl rand -base64 32`)
   - `SECRET_KEY`: JWT signing key (generate: `python3 -c "import secrets; print(secrets.token_urlsafe(32))"`)
   - `CORS_ORIGINS`: Set to your frontend domain, e.g., `["https://ztp.example.com"]`
   - `DEBUG`: Set to `false` in production

4. **Build and start containers**
   ```bash
   docker-compose -f docker-compose.cloud.yml build
   docker-compose -f docker-compose.cloud.yml up -d
   ```

5. **Verify deployment**
   ```bash
   # Check container status
   docker-compose -f docker-compose.cloud.yml ps

   # View logs
   docker-compose -f docker-compose.cloud.yml logs -f backend

   # Test API
   curl http://localhost/api/v1/health
   ```

6. **Access the dashboard**
   - Open `http://<your-server-ip>` in a browser
   - Login: `admin@example.com` / `admin123`
   - **IMPORTANT: Change default credentials immediately!**

### Production Setup (HTTPS with Let's Encrypt)

1. **Install Nginx as reverse proxy (outside of Docker)**
   ```bash
   sudo apt-get install nginx certbot python3-certbot-nginx
   ```

2. **Create Nginx configuration** at `/etc/nginx/sites-available/ztp`:
   ```nginx
   server {
       server_name ztp.example.com;
       listen 80;
       location / {
           proxy_pass http://localhost:80;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
   }
   ```

3. **Enable Nginx and get certificate**
   ```bash
   sudo ln -s /etc/nginx/sites-available/ztp /etc/nginx/sites-enabled/ztp
   sudo certbot --nginx -d ztp.example.com
   ```

4. **Update `CORS_ORIGINS` in `.env.cloud`**
   ```bash
   CORS_ORIGINS=["https://ztp.example.com"]
   ```

5. **Restart containers**
   ```bash
   docker-compose -f docker-compose.cloud.yml down
   docker-compose -f docker-compose.cloud.yml up -d
   ```

### Database Backups

```bash
# Manual backup
docker-compose -f docker-compose.cloud.yml exec db pg_dump -U ztp ztp > backup.sql

# Restore from backup
docker-compose -f docker-compose.cloud.yml exec -T db psql -U ztp ztp < backup.sql
```

### Monitoring Logs

```bash
# Backend logs
docker-compose -f docker-compose.cloud.yml logs -f backend

# Database logs
docker-compose -f docker-compose.cloud.yml logs -f db

# All services
docker-compose -f docker-compose.cloud.yml logs -f
```

---

## On-Premise Agent Deployment

### Option 1: Docker (Recommended for most users)

1. **Create agent configuration**
   ```bash
   cp agent/.env.example agent/.env
   nano agent/.env
   ```

   Update:
   - `ZTP_BACKEND_URL`: Cloud server URL (e.g., `https://ztp.example.com`)
   - `ZTP_API_KEY`: Agent API key (obtain from cloud dashboard)
   - `ZTP_SUBNET_CIDR`: Local network to scan (e.g., `10.0.0.0/24`)
   - `ZTP_SSH_USERNAME`: Device SSH username
   - `ZTP_SSH_PASSWORD`: Device SSH password
   - `ZTP_SNMP_COMMUNITY`: SNMP community string
   - `ZTP_SSL_VERIFY`: Set to `false` only if using self-signed certs

2. **Start agent**
   ```bash
   docker-compose -f docker-compose.agent.yml up -d
   ```

3. **Check agent status**
   ```bash
   docker-compose -f docker-compose.agent.yml logs -f agent
   ```

   Expected output:
   ```
   Connecting to backend: https://ztp.example.com
   Registering agent...
   Agent registered successfully
   Starting discovery loop...
   ```

### Option 2: Linux Systemd Service (Bare Metal)

1. **Run installer script**
   ```bash
   sudo bash agent/install-agent.sh
   ```

   The script will:
   - Verify Python 3.11+
   - Install system dependencies (snmp, openssh-client)
   - Create `/opt/ztp-agent` directory
   - Install Python dependencies
   - Prompt for configuration
   - Create `/etc/opt/ztp-agent/.env`
   - Create systemd service

2. **Start the service**
   ```bash
   sudo systemctl start ztp-agent
   sudo systemctl enable ztp-agent
   ```

3. **Check status**
   ```bash
   sudo systemctl status ztp-agent
   sudo journalctl -u ztp-agent -f
   ```

---

## Agent Registration & API Key

The agent needs an API key to authenticate with the backend. Follow these steps:

1. **Access cloud dashboard** as admin
2. **Navigate to Admin → Agents** (feature to be implemented)
3. **Create new agent** with name and subnet info
4. **Copy the API key**
5. **Paste into agent `.env`** as `ZTP_API_KEY`
6. **Restart agent**

**Temporary workaround** (until agent admin UI is built):
```bash
# SSH into cloud server
docker-compose -f docker-compose.cloud.yml exec db psql -U ztp ztp

# In psql:
INSERT INTO agents (id, tenant_id, name, api_key_hash, subnet_cidr, last_seen_at)
VALUES (gen_random_uuid(), '00000000-0000-0000-0000-000000000000', 'on-prem-agent', crypt('your-api-key', gen_salt('bf')), '10.0.0.0/24', now());
```

---

## Device Discovery Flow

Once the agent is running:

1. **Agent discovers local devices** via SNMP and SSH fingerprint (every 300 seconds)
2. **Reports to cloud** via `POST /api/v1/agent/devices/sync`
3. **Dashboard updates** with new devices (IP, vendor, status)
4. **Admin applies templates** from dashboard
5. **Agent fetches job** via `GET /api/v1/agent/jobs/pending` (every 15 seconds)
6. **Agent executes** configuration via SSH (netmiko)
7. **Agent reports status** and logs back to cloud

---

## Troubleshooting

### Agent cannot connect to backend
```bash
# Check agent logs
docker-compose -f docker-compose.agent.yml logs agent
# or
sudo journalctl -u ztp-agent -n 50

# Test connectivity
curl -H "X-Agent-API-Key: <your-api-key>" https://ztp.example.com/api/v1/agent/heartbeat
```

### Device discovery not working
- Verify agent is on same network as devices
- Check SNMP community string: `snmpwalk -c <community> -v2c <device-ip> sysDescr`
- Check SSH access: `ssh admin@<device-ip>`
- View discovery logs: `docker logs <agent-container> | grep discovery`

### SSL certificate errors
- If using self-signed cert: Set `ZTP_SSL_VERIFY=false` in agent `.env`
- For production: Use Let's Encrypt (see HTTPS section above)

### Database connection errors
- Check database credentials in `.env.cloud`
- Verify network connectivity: `docker-compose -f docker-compose.cloud.yml logs db`
- Check storage: `docker volume ls`

---

## Performance Tuning

### Increase agent polling frequency
Edit agent `.env`:
```
ZTP_POLL_INTERVAL=5          # Check for jobs every 5 seconds (default: 15)
ZTP_DISCOVERY_INTERVAL=120   # Scan network every 2 minutes (default: 300)
```

### Database optimization
```bash
# Enable PostgreSQL connection pooling (pgBouncer)
# Increase shared_buffers in postgres.conf
# Set up read replicas for large deployments
```

### Container resource limits
Edit `docker-compose.cloud.yml`:
```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: '1'
          memory: 512M
```

---

## Scaling & High Availability

For production deployments with multiple agents:

1. **Load balancer**: Place nginx behind AWS ALB / DigitalOcean Load Balancer
2. **Database replication**: Set up PostgreSQL streaming replication
3. **Horizontal scaling**: Run multiple backend instances behind load balancer
4. **Caching**: Add Redis for session/template caching

Example Kubernetes deployment coming soon.

---

## Upgrading

1. **Pull latest code**
   ```bash
   git pull origin main
   ```

2. **Rebuild containers**
   ```bash
   docker-compose -f docker-compose.cloud.yml build --no-cache
   ```

3. **Restart services** (migrations run automatically)
   ```bash
   docker-compose -f docker-compose.cloud.yml down
   docker-compose -f docker-compose.cloud.yml up -d
   ```

4. **Verify**
   ```bash
   docker-compose -f docker-compose.cloud.yml logs backend
   ```

---

## Security Checklist

- [ ] Changed default admin password
- [ ] Generated strong `SECRET_KEY`
- [ ] Set appropriate `CORS_ORIGINS`
- [ ] Enabled HTTPS (Let's Encrypt)
- [ ] Disabled `DEBUG` mode
- [ ] Set `ZTP_SSL_VERIFY=true` in agent for production
- [ ] Used strong SNMP community string
- [ ] Restricted SSH credentials to minimal required devices
- [ ] Set up database backups
- [ ] Configured firewall rules (allow 80, 443 only)
- [ ] Enabled agent log rotation
- [ ] Used environment variables for all secrets (never hardcode)

---

## Support

For issues or questions:
1. Check logs: `docker-compose logs [service]`
2. Review troubleshooting section above
3. Open an issue with logs and configuration (remove secrets)
