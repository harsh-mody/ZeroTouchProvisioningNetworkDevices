# Environment Configuration Guide

Complete guide for configuring ZTP Platform environments.

## Environment Variables

### Backend (.env or environment)

```bash
# Database Configuration
DATABASE_URL=postgresql+asyncpg://ztp:password@localhost:5432/ztp
DATABASE_ECHO=false

# JWT Configuration
JWT_SECRET=your-super-secret-key-change-this-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# CORS Configuration
CORS_ORIGINS=["http://localhost:3000","https://example.com"]

# Server Configuration
DEBUG=false
LOG_LEVEL=INFO

# Agent Configuration
AGENT_HEARTBEAT_INTERVAL=60
AGENT_TIMEOUT=30
```

### Frontend (.env.local)

```bash
# API Configuration
VITE_API_URL=http://localhost:8000/api/v1

# Application Configuration
VITE_APP_NAME=ZTP Platform
VITE_APP_VERSION=1.0.0

# Feature Flags
VITE_ENABLE_ANALYTICS=false
VITE_ENABLE_DEBUG=false
```

### Agent (.env)

```bash
# Backend Configuration
ZTP_BACKEND_URL=http://localhost:8000
ZTP_API_KEY=your-agent-api-key

# Discovery Configuration
DISCOVERY_INTERVAL=300
SNMP_TIMEOUT=10
SSH_TIMEOUT=30

# Device Configuration
DEFAULT_SSH_PORT=22
DEFAULT_SNMP_PORT=161

# Logging
LOG_LEVEL=INFO
LOG_FILE=/var/log/ztp-agent.log
```

## Development Environment (.env.development)

```bash
# Database - Local PostgreSQL
DATABASE_URL=postgresql+asyncpg://ztp:ztp_password@localhost:5432/ztp_dev

# JWT
JWT_SECRET=dev-secret-key-not-for-production
JWT_EXPIRATION_HOURS=24

# CORS - Allow all for development
CORS_ORIGINS=["*"]

# Logging
DEBUG=true
LOG_LEVEL=DEBUG

# Email (if needed)
SMTP_SERVER=localhost
SMTP_PORT=1025
```

## Staging Environment (.env.staging)

```bash
# Database - Production-like but separate
DATABASE_URL=postgresql+asyncpg://ztp:${DB_PASSWORD}@postgres-staging.example.com:5432/ztp_staging

# JWT
JWT_SECRET=${STAGING_JWT_SECRET}
JWT_EXPIRATION_HOURS=24

# CORS - Limited to staging domain
CORS_ORIGINS=["https://staging.example.com"]

# Logging
DEBUG=false
LOG_LEVEL=INFO

# Monitoring
SENTRY_DSN=${SENTRY_STAGING_DSN}
```

## Production Environment (.env.production)

```bash
# Database - Managed PostgreSQL
DATABASE_URL=postgresql+asyncpg://ztp:${DB_PASSWORD}@postgres.example.com:5432/ztp_prod

# JWT
JWT_SECRET=${PRODUCTION_JWT_SECRET}
JWT_EXPIRATION_HOURS=24

# CORS - Strict production domains
CORS_ORIGINS=["https://ztp.example.com","https://api.ztp.example.com"]

# Logging & Monitoring
DEBUG=false
LOG_LEVEL=WARNING
SENTRY_DSN=${SENTRY_PRODUCTION_DSN}

# Security
SECURE_COOKIES=true
HTTPS_ONLY=true

# Rate Limiting
RATE_LIMIT_ENABLED=true
RATE_LIMIT_REQUESTS=1000
RATE_LIMIT_PERIOD=3600
```

## Docker Environment Variables

### docker-compose.cloud.yml

```yaml
environment:
  # Backend
  DATABASE_URL: postgresql+asyncpg://ztp:ztp_password@postgres:5432/ztp
  JWT_SECRET: ${JWT_SECRET:-dev-secret}
  CORS_ORIGINS: '["http://localhost:3000"]'
  
  # Frontend (passed via docker)
  VITE_API_URL: http://localhost:8000/api/v1
```

### docker-compose.agent.yml

```yaml
environment:
  ZTP_BACKEND_URL: http://backend:8000
  ZTP_API_KEY: ${AGENT_API_KEY}
  DISCOVERY_INTERVAL: 300
  LOG_LEVEL: INFO
```

## Database Configuration

### PostgreSQL Connection String

```
postgresql+asyncpg://[user]:[password]@[host]:[port]/[database]
```

Examples:
```bash
# Local development
postgresql+asyncpg://ztp:ztp_password@localhost:5432/ztp_dev

# Docker Compose
postgresql+asyncpg://ztp:ztp_password@postgres:5432/ztp

# Remote production
postgresql+asyncpg://ztp:${DB_PASSWORD}@prod-db.example.com:5432/ztp_prod
```

### Connection Pool Settings

```python
# In SQLAlchemy
engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=3600,
)
```

## JWT Configuration

### Secret Key Generation

```bash
# Generate strong JWT secret
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Output: cw-q5BnREj5bNkp2yC4qN_dZkL8dU0K3cZ9Z5K_l8kI
```

### Token Expiration

- Development: 24 hours
- Staging: 12 hours
- Production: 24 hours (or configure via JWT_EXPIRATION_HOURS)

## CORS Configuration

### Development
```python
CORS_ORIGINS = ["http://localhost:3000", "http://localhost:8000"]
```

### Staging
```python
CORS_ORIGINS = ["https://staging.example.com"]
```

### Production
```python
CORS_ORIGINS = [
    "https://ztp.example.com",
    "https://api.ztp.example.com"
]
```

## Logging Configuration

### Levels
- DEBUG: 10 - Detailed debugging information
- INFO: 20 - General informational messages
- WARNING: 30 - Warning messages (default)
- ERROR: 40 - Error messages
- CRITICAL: 50 - Critical errors

### Log Format

```python
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
```

## Security Configuration

### SSL/TLS
```bash
# Generate self-signed certificate
openssl req -x509 -newkey rsa:4096 -nodes -out cert.pem -keyout key.pem -days 365
```

### Password Security
```python
# Backend uses bcrypt with default parameters
# Cost factor: 12 (can be adjusted via BCRYPT_LOG_ROUNDS env var)
```

## Email Configuration (Optional)

```bash
# SMTP Server
SMTP_SERVER=smtp.example.com
SMTP_PORT=587
SMTP_USERNAME=${SMTP_USER}
SMTP_PASSWORD=${SMTP_PASSWORD}
SMTP_USE_TLS=true

# Email Templates
EMAIL_FROM=noreply@ztp.example.com
EMAIL_TEMPLATES_DIR=/app/templates/email
```

## Monitoring & Observability

### Sentry Configuration
```bash
SENTRY_DSN=https://key@sentry.example.com/123456
SENTRY_ENVIRONMENT=production
SENTRY_TRACES_SAMPLE_RATE=0.1
```

### Metrics
```bash
PROMETHEUS_ENABLED=true
PROMETHEUS_PORT=9090
```

## Agent Discovery Settings

### SNMP
```bash
SNMP_VERSION=2c
SNMP_COMMUNITY=public
SNMP_TIMEOUT=10
SNMP_RETRIES=3
SNMP_PORT=161
```

### SSH
```bash
SSH_PORT=22
SSH_TIMEOUT=30
SSH_KEY_FILE=/home/agent/.ssh/id_rsa
SSH_VERIFY_HOST_KEY=true
```

### Device Discovery
```bash
# Network ranges to scan
DISCOVERY_NETWORKS=["192.168.1.0/24","10.0.0.0/8"]

# Scan interval (seconds)
DISCOVERY_INTERVAL=300

# Parallel scans
PARALLEL_SCANS=10
```

## Configuration by Deployment Type

### Local Development
```bash
# Use .env.local or .env.development
make dev
```

### Docker Compose
```bash
# Use docker-compose.cloud.yml
docker-compose -f docker-compose.cloud.yml up
```

### Kubernetes
```bash
# Create ConfigMap and Secrets
kubectl create configmap ztp-config --from-env-file=.env.production
kubectl create secret generic ztp-secrets --from-literal=JWT_SECRET=...
```

### Cloud Platform (DigitalOcean App)
```yaml
# app.yaml
services:
  - name: backend
    environment:
      - key: DATABASE_URL
        scope: RUN_AND_BUILD_TIME
        value: ${db.connection_string}
      - key: JWT_SECRET
        scope: RUN_AND_BUILD_TIME
        value: ${jwt_secret}
```

## Validation Checklist

- [ ] Database connection works
- [ ] JWT secret is set (and not the default)
- [ ] CORS origins are correct for environment
- [ ] Logging level is appropriate
- [ ] All required environment variables are set
- [ ] Sensitive values are not hardcoded
- [ ] Database migrations ran successfully
- [ ] Seed data loaded (if applicable)
- [ ] Frontend API URL points to correct backend
- [ ] Agent is connected and reporting

## Troubleshooting

### Connection Refused
```bash
# Check if PostgreSQL is running
docker-compose logs postgres

# Verify DATABASE_URL
echo $DATABASE_URL
```

### JWT Token Errors
```bash
# Verify JWT_SECRET is set
echo $JWT_SECRET

# Check token expiration
# Token should be renewed every JWT_EXPIRATION_HOURS
```

### CORS Errors
```bash
# Check CORS_ORIGINS setting
# In browser console: "Access to XMLHttpRequest blocked by CORS policy"
# Verify frontend origin matches CORS_ORIGINS

# For development: CORS_ORIGINS=["*"] (NOT for production)
```

### Database Migrations Failed
```bash
# Check Alembic status
cd backend && alembic current

# Manual migration reset (development only)
alembic downgrade base
alembic upgrade head
```

## Best Practices

1. **Never commit .env files** - Use .env.example instead
2. **Rotate secrets regularly** - Especially JWT_SECRET
3. **Use environment-specific configs** - Different for dev/staging/prod
4. **Log sensitive data** - Keep logs clean for security
5. **Monitor configuration changes** - Track when secrets are rotated
6. **Document all variables** - Keep this guide updated
7. **Use secrets management** - HashiCorp Vault, AWS Secrets, etc.
8. **Test configuration** - Validate on startup with clear error messages
