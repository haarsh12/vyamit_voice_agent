# Docker Deployment Guide - Vyamit Voice Stream

This guide covers deploying Vyamit using Docker and Docker Compose for development, staging, and production environments.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Quick Start](#quick-start)
3. [Environment Configuration](#environment-configuration)
4. [Development Setup](#development-setup)
5. [Production Deployment](#production-deployment)
6. [Service Architecture](#service-architecture)
7. [Troubleshooting](#troubleshooting)
8. [Maintenance](#maintenance)

---

## Prerequisites

### Required Software

- **Docker**: 20.10 or higher
- **Docker Compose**: 2.0 or higher
- **Git**: For cloning the repository

### Installation

**Windows**:
```powershell
# Install Docker Desktop for Windows
# Download from: https://www.docker.com/products/docker-desktop
```

**Linux**:
```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

**macOS**:
```bash
# Install Docker Desktop for Mac
# Download from: https://www.docker.com/products/docker-desktop
```

### Verify Installation

```bash
docker --version
# Should output: Docker version 20.10.x or higher

docker-compose --version
# Should output: Docker Compose version 2.x.x or higher
```

---

## Quick Start

### 1. Clone Repository

```bash
git clone <repository-url>
cd manthan_hack
```

### 2. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your credentials
# See Environment Configuration section below
```

### 3. Add GCP Credentials

```bash
# Place your GCP service account JSON file
cp /path/to/your/gcp-service-account.json ./gcp-credentials.json

# Ensure it's not tracked by git
# (Already in .gitignore)
```

### 4. Start Services

```bash
# Start essential services (database + backend)
docker-compose up -d

# Or start all services including website, redis, worker
docker-compose --profile full up -d
```

### 5. Verify Deployment

```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs -f backend

# Test API
curl http://localhost:8000/health
# Should return: {"status":"ok","database_configured":true}

# Access API docs
# Open browser: http://localhost:8000/docs
```

---

## Environment Configuration

### Required Variables

Create a `.env` file in the project root (copy from `.env.example`):

```bash
# Database
POSTGRES_USER=vyamit
POSTGRES_PASSWORD=your_secure_database_password_here
POSTGRES_DB=vyamit_db

# Application
APP_NAME=Vyamit
ENVIRONMENT=production
LOG_LEVEL=INFO

# Security (CHANGE THESE!)
JWT_SECRET_KEY=your-super-secret-jwt-key-at-least-32-characters-long
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7

# Google Cloud
GOOGLE_APPLICATION_CREDENTIALS_PATH=./gcp-credentials.json
GOOGLE_CLOUD_PROJECT=your-gcp-project-id

# LiveKit
LIVEKIT_URL=wss://your-livekit-server.livekit.cloud
LIVEKIT_API_KEY=your-livekit-api-key
LIVEKIT_API_SECRET=your-livekit-api-secret

# SMS Provider
SMS_API_KEY=your-msg91-api-key
SMS_SENDER_ID=VYAMIT

# CORS
ALLOWED_ORIGINS=http://localhost:3000,https://vyamit.com
```

### Generate Secure Secrets

```bash
# Generate JWT secret key
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Generate database password
python -c "import secrets; print(secrets.token_urlsafe(24))"
```

### GCP Service Account Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Navigate to IAM & Admin > Service Accounts
3. Create a new service account
4. Grant these roles:
   - Vertex AI User
   - Storage Object Admin (if using Cloud Storage)
5. Create and download JSON key
6. Place it as `gcp-credentials.json` in project root

---

## Development Setup

### Start Development Environment

```bash
# Start with live code reloading
docker-compose -f docker-compose.dev.yml up

# Or modify docker-compose.yml to mount source as volumes
# Already configured in the main docker-compose.yml
```

### Development Workflow

1. **Code Changes**: Edit files locally
2. **Backend Auto-reload**: FastAPI automatically reloads on changes
3. **View Logs**: `docker-compose logs -f backend`
4. **Run Tests**: `docker-compose exec backend pytest`

### Useful Development Commands

```bash
# Access backend shell
docker-compose exec backend /bin/bash

# Run database migrations
docker-compose exec backend alembic upgrade head

# Create new migration
docker-compose exec backend alembic revision --autogenerate -m "description"

# Access PostgreSQL
docker-compose exec db psql -U vyamit -d vyamit_db

# View database tables
docker-compose exec db psql -U vyamit -d vyamit_db -c "\dt"

# Check vector extension
docker-compose exec db psql -U vyamit -d vyamit_db -c "SELECT * FROM pg_extension WHERE extname='vector';"
```

---

## Production Deployment

### Production Checklist

- [ ] All environment variables set in `.env`
- [ ] Strong passwords and secrets configured
- [ ] GCP credentials file present
- [ ] LiveKit credentials configured
- [ ] SMS provider credentials set
- [ ] ALLOWED_ORIGINS configured correctly
- [ ] Backups configured
- [ ] Monitoring set up

### Deploy to Production

```bash
# Build images
docker-compose build --no-cache

# Start services in detached mode
docker-compose up -d

# Check health
docker-compose ps
docker-compose logs backend | grep "started"

# Run database migrations
docker-compose exec backend alembic upgrade head

# Verify API is accessible
curl https://your-domain.com/health
```

### Production Environment Variables

Additional variables for production:

```bash
# In .env file
ENVIRONMENT=production
LOG_LEVEL=WARNING  # or INFO
ALLOWED_ORIGINS=https://your-domain.com,https://www.your-domain.com

# Optional: Monitoring
SENTRY_DSN=your-sentry-dsn
```

### SSL/TLS Configuration

If running behind a reverse proxy (recommended):

```bash
# Install and configure nginx or Caddy
# Example nginx configuration:

server {
    listen 443 ssl http2;
    server_name api.your-domain.com;
    
    ssl_certificate /etc/letsencrypt/live/api.your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.your-domain.com/privkey.pem;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## Service Architecture

### Services Overview

The Docker Compose setup includes these services:

#### 1. Database (db)
- **Image**: `ankane/pgvector:latest`
- **Port**: 5432
- **Purpose**: PostgreSQL with pgvector extension
- **Volume**: `postgres_data` for persistence
- **Health Check**: Ensures database is ready before backend starts

#### 2. Backend (backend)
- **Build**: `./backend_app/Dockerfile`
- **Port**: 8000
- **Purpose**: FastAPI application server
- **Dependencies**: Requires `db` to be healthy
- **Command**: Runs migrations then starts uvicorn

#### 3. Website (website) [Optional]
- **Build**: `./vyamit_website/Dockerfile`
- **Port**: 3000 (mapped to 80 in container)
- **Purpose**: React marketing website
- **Profile**: `full` (only starts with `--profile full`)

#### 4. Redis (redis) [Optional]
- **Image**: `redis:7-alpine`
- **Port**: 6379
- **Purpose**: Caching layer (future use)
- **Profile**: `full`

#### 5. Worker (worker) [Optional]
- **Build**: Same as backend
- **Purpose**: Background job processing (embeddings)
- **Profile**: `full`

### Network

All services communicate via `vyamit-network` bridge network.

### Volumes

- `postgres_data`: Persists database data
- `redis_data`: Persists Redis cache (if enabled)

---

## Service Management

### Starting Services

```bash
# Start essential services (db + backend)
docker-compose up -d

# Start all services
docker-compose --profile full up -d

# Start specific service
docker-compose up -d backend

# Start and view logs
docker-compose up
```

### Stopping Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (WARNING: deletes data)
docker-compose down -v

# Stop specific service
docker-compose stop backend
```

### Restarting Services

```bash
# Restart all services
docker-compose restart

# Restart specific service
docker-compose restart backend
```

### Viewing Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend

# Last 100 lines
docker-compose logs --tail=100 backend

# Since specific time
docker-compose logs --since 2024-01-01T00:00:00 backend
```

### Scaling Services

```bash
# Run multiple backend instances
docker-compose up -d --scale backend=3

# Note: You'll need a load balancer in front
```

---

## Troubleshooting

### Common Issues

#### 1. Database Connection Failed

**Symptom**: Backend logs show `could not connect to server`

**Solution**:
```bash
# Check database is running
docker-compose ps db

# Check database logs
docker-compose logs db

# Restart database
docker-compose restart db

# Wait for health check
docker-compose exec backend sh -c 'until pg_isready -h db -U vyamit; do sleep 1; done'
```

#### 2. Backend Won't Start

**Symptom**: Backend exits immediately or shows errors

**Solution**:
```bash
# Check logs
docker-compose logs backend

# Common issues:
# - Missing environment variables
# - Database not ready (wait for health check)
# - Migration failure

# Try running migrations manually
docker-compose exec backend alembic upgrade head
```

#### 3. GCP Credentials Not Found

**Symptom**: `Vertex AI authentication failed`

**Solution**:
```bash
# Verify file exists
ls -l gcp-credentials.json

# Check it's mounted in container
docker-compose exec backend ls -l /app/credentials/

# Verify path in .env
grep GOOGLE_APPLICATION_CREDENTIALS .env
```

#### 4. Port Already in Use

**Symptom**: `Bind for 0.0.0.0:8000 failed: port is already allocated`

**Solution**:
```bash
# Find process using port
# Windows:
netstat -ano | findstr :8000

# Linux/Mac:
lsof -i :8000

# Change port in docker-compose.yml
ports:
  - "8001:8000"  # Use different external port
```

#### 5. Out of Memory

**Symptom**: Container crashes or is killed by OOM

**Solution**:
```bash
# Increase Docker memory limit
# Docker Desktop: Settings > Resources > Memory

# Or add memory limits to docker-compose.yml
services:
  backend:
    mem_limit: 1g
    mem_reservation: 512m
```

---

## Maintenance

### Database Backups

#### Manual Backup

```bash
# Create backup
docker-compose exec db pg_dump -U vyamit vyamit_db > backup_$(date +%Y%m%d_%H%M%S).sql

# Or with compression
docker-compose exec db pg_dump -U vyamit vyamit_db | gzip > backup_$(date +%Y%m%d_%H%M%S).sql.gz
```

#### Restore from Backup

```bash
# Restore uncompressed backup
cat backup.sql | docker-compose exec -T db psql -U vyamit vyamit_db

# Restore compressed backup
gunzip -c backup.sql.gz | docker-compose exec -T db psql -U vyamit vyamit_db
```

#### Automated Backups

Add to crontab:

```bash
# Daily backup at 2 AM
0 2 * * * cd /path/to/manthan_hack && docker-compose exec -T db pg_dump -U vyamit vyamit_db | gzip > /backups/vyamit_$(date +\%Y\%m\%d).sql.gz

# Keep only last 7 days
0 3 * * * find /backups -name "vyamit_*.sql.gz" -mtime +7 -delete
```

### Database Maintenance

```bash
# Vacuum and analyze (reclaim space, update statistics)
docker-compose exec db psql -U vyamit -d vyamit_db -c "VACUUM ANALYZE;"

# Reindex (if performance degrades)
docker-compose exec db psql -U vyamit -d vyamit_db -c "REINDEX DATABASE vyamit_db;"

# Check database size
docker-compose exec db psql -U vyamit -d vyamit_db -c "SELECT pg_size_pretty(pg_database_size('vyamit_db'));"
```

### Updating Images

```bash
# Pull latest base images
docker-compose pull

# Rebuild images
docker-compose build --no-cache

# Restart services with new images
docker-compose up -d
```

### Logs Rotation

```bash
# Configure Docker log rotation
# Add to /etc/docker/daemon.json

{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}

# Restart Docker daemon
sudo systemctl restart docker
```

### Monitoring

```bash
# Resource usage
docker stats

# Specific service
docker stats vyamit-backend

# Check health
docker-compose ps

# Inspect service
docker inspect vyamit-backend
```

---

## Performance Tuning

### Backend Workers

Adjust worker count based on available CPU cores:

```yaml
# In docker-compose.yml
services:
  backend:
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

Formula: `workers = (2 * CPU_CORES) + 1`

### Database Connections

Tune connection pool size:

```bash
# In .env or docker-compose.yml
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10
```

### Database Performance

```sql
-- Add these to PostgreSQL config if needed
-- (create docker-compose override)

max_connections = 100
shared_buffers = 256MB
effective_cache_size = 1GB
work_mem = 10MB
maintenance_work_mem = 128MB
```

---

## Security Best Practices

### 1. Secrets Management

```bash
# Never commit .env file
# Use Docker secrets for production

# Create secrets
echo "my_db_password" | docker secret create db_password -

# Reference in docker-compose.yml
secrets:
  db_password:
    external: true
```

### 2. Network Isolation

```yaml
# Don't expose unnecessary ports
# Only expose backend port, keep database internal

services:
  db:
    # Remove ports section
    # ports:
    #   - "5432:5432"  # Remove this
```

### 3. Run as Non-Root

```dockerfile
# In Dockerfile
RUN adduser --disabled-password --gecos '' appuser
USER appuser
```

### 4. Regular Updates

```bash
# Update base images monthly
docker-compose pull
docker-compose build --no-cache
docker-compose up -d
```

---

## CI/CD Integration

### GitHub Actions Example

```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Build and push Docker images
        run: |
          docker-compose build
          docker-compose push
      
      - name: Deploy to server
        run: |
          ssh user@server 'cd /app && docker-compose pull && docker-compose up -d'
```

---

## Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [PostgreSQL Docker Image](https://hub.docker.com/_/postgres)
- [pgvector Documentation](https://github.com/pgvector/pgvector)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/docker/)

---

## Support

For issues specific to Vyamit deployment:
1. Check this guide first
2. Review project documentation (README.md, Memory.md)
3. Check GitHub issues
4. Contact the development team

---

**Last Updated**: January 2025  
**Docker Version**: 20.10+  
**Docker Compose Version**: 2.0+
