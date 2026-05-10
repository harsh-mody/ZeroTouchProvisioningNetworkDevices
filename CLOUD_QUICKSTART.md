# ZTP Platform - Cloud Deployment Quick Start

Get the ZTP Platform running on Digital Ocean (or any cloud provider) in 5 minutes.

## Prerequisites

✅ Docker & Docker Compose installed  
✅ Repository cloned  
✅ 2GB+ RAM droplet  

## Deploy to Cloud

### 1. Create Configuration

```bash
cp .env.cloud.example .env.cloud
```

Edit `.env.cloud` and set:

```bash
# Generate new secrets:
DB_PASSWORD=$(openssl rand -base64 32)
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")

# Update .env.cloud with these values
nano .env.cloud
```

**Minimum secure settings:**
```
DB_NAME=ztp
DB_USER=ztp
DB_PASSWORD=<generated-password>
SECRET_KEY=<generated-secret>
CORS_ORIGINS=["*"]
DEBUG=false
PORT=80
```

### 2. Build & Start

```bash
# Build all containers (takes ~2-3 minutes)
docker-compose -f docker-compose.cloud.yml build

# Start services (takes ~30 seconds)
docker-compose -f docker-compose.cloud.yml up -d

# Verify all running
docker-compose -f docker-compose.cloud.yml ps
```

Expected output:
```
NAME      STATUS
ztp-db            Up (healthy)
ztp-backend       Up (healthy)
ztp-frontend      Up (healthy)
```

### 3. Access Dashboard

Open browser: `http://<your-server-ip>`

**Default login:**
- Email: `admin@example.com`
- Password: `admin123`

⚠️ **Change this password immediately in production!**

### 4. (Optional) Setup HTTPS

For production, add SSL:

```bash
sudo apt-get install certbot nginx
sudo certbot certonly --standalone -d ztp.example.com
# Point nginx to containers on :80, SSL termination at nginx
```

---

## Deploy Agent On-Premise

### 1. Configure Agent

```bash
cp agent/.env.example agent/.env
nano agent/.env
```

Update for cloud:
```
ZTP_BACKEND_URL=https://ztp.example.com
ZTP_API_KEY=<get-from-dashboard>
ZTP_SUBNET_CIDR=192.168.1.0/24
ZTP_SSH_USERNAME=admin
ZTP_SSH_PASSWORD=admin
ZTP_SSL_VERIFY=true
```

### 2. Start Agent (Docker)

```bash
docker-compose -f docker-compose.agent.yml up -d
docker-compose -f docker-compose.agent.yml logs -f
```

**Or** systemd service:
```bash
sudo bash agent/install-agent.sh
sudo systemctl start ztp-agent
sudo journalctl -u ztp-agent -f
```

### 3. Verify Agent Connected

In cloud dashboard, devices should appear automatically within 60 seconds.

---

## Complete Workflow

1. **Agent discovers device** → dashboard shows it
2. **Apply template** from device detail page
3. **View job execution** in Jobs page with live logs
4. **Device configured** via SSH

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `docker: command not found` | Install Docker: `curl -sSL https://get.docker.com \| sh` |
| Frontend shows "Cannot connect to API" | Check CORS_ORIGINS in .env.cloud, verify port 80 open |
| Agent can't reach backend | Verify ZTP_BACKEND_URL is correct, check firewall |
| No devices appearing | Check agent logs, verify SNMP access to devices |

---

## Monitoring

```bash
# View all logs
docker-compose -f docker-compose.cloud.yml logs -f

# Just backend API
docker-compose -f docker-compose.cloud.yml logs -f backend

# Check storage usage
docker volume ls
docker volume inspect ztp-platform_pgdata
```

---

## What's Next?

- [ ] Change default admin password
- [ ] Configure HTTPS (Let's Encrypt)
- [ ] Create agent API keys for on-prem agents
- [ ] Test device discovery and template application
- [ ] Set up database backups
- [ ] Configure monitoring alerts

See [DEPLOYMENT.md](./DEPLOYMENT.md) for advanced configuration.
