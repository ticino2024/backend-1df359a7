# Deployment Guide

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Development](#local-development)
3. [Docker Deployment](#docker-deployment)
4. [Production Deployment](#production-deployment)
5. [Environment Configuration](#environment-configuration)
6. [Database Setup](#database-setup)
7. [Monitoring](#monitoring)
8. [Troubleshooting](#troubleshooting)

## Prerequisites

### Required Software

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (for containerized deployment)

### Required Skills

- Basic understanding of REST APIs
- Familiarity with PostgreSQL
- Basic Docker knowledge (for containerized deployment)

## Local Development

### 1. Clone Repository

```bash
git clone <repository-url>
cd user-management-api
```

### 2. Set Up Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
cp .env.example .env
# Edit .env with your configuration
```

Required environment variables:
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `SECRET_KEY`: JWT secret key (generate a secure random key)

### 5. Set Up Database

```bash
# Create database
createdb userdb

# Run migrations
alembic upgrade head
```

### 6. Start Redis

```bash
redis-server
```

### 7. Run Application

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### 8. Access Documentation

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Docker Deployment

### Quick Start

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

### Custom Configuration

1. **Edit docker-compose.yml** for custom settings
2. **Set environment variables** in docker-compose.yml or .env file
3. **Build and start**:

```bash
docker-compose up -d --build
```

### Container Management

```bash
# View running containers
docker-compose ps

# Restart a service
docker-compose restart api

# View logs for specific service
docker-compose logs -f postgres

# Execute command in container
docker-compose exec api bash

# Stop and remove volumes (WARNING: deletes data)
docker-compose down -v
```

## Production Deployment

### 1. Server Preparation

#### Update System

```bash
sudo apt update && sudo apt upgrade -y
```

#### Install Dependencies

```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 2. Application Setup

```bash
# Clone repository
git clone <repository-url>
cd user-management-api

# Create production environment file
cp .env.example .env
nano .env  # Edit with production values
```

### 3. Security Configuration

#### Generate Secure Keys

```bash
# Generate SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Generate ENCRYPTION_KEY
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

#### Update .env File

```env
ENV=production
DEBUG=False
SECRET_KEY=<generated-secret-key>
ENCRYPTION_KEY=<generated-encryption-key>

# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/userdb

# Redis
REDIS_URL=redis://localhost:6379/0

# CORS - Set specific origins
ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
```

### 4. SSL/TLS Setup

#### Using Nginx as Reverse Proxy

1. **Install Nginx**:

```bash
sudo apt install nginx
```

2. **Configure Nginx**:

Create `/etc/nginx/sites-available/userapi`:

```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    
    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    # SSL Configuration
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Security Headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "DENY" always;
    add_header X-Content-Type-Options "nosniff" always;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

3. **Enable Site**:

```bash
sudo ln -s /etc/nginx/sites-available/userapi /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

4. **Get SSL Certificate** (Let's Encrypt):

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

### 5. Start Application

```bash
docker-compose up -d
```

### 6. Database Migrations

```bash
docker-compose exec api alembic upgrade head
```

### 7. Create Admin User

```bash
# Connect to database
docker-compose exec postgres psql -U postgres -d userdb

# Or use API to register first user, then update role to admin
```

## Environment Configuration

### Development

```env
ENV=development
DEBUG=True
LOG_LEVEL=DEBUG
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/userdb
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=dev-secret-key
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
```

### Production

```env
ENV=production
DEBUG=False
LOG_LEVEL=INFO
DATABASE_URL=postgresql+asyncpg://user:password@db-server:5432/userdb
REDIS_URL=redis://redis-server:6379/0
SECRET_KEY=<secure-random-key>
ALLOWED_ORIGINS=https://yourdomain.com
ALLOWED_HOSTS=yourdomain.com
RATE_LIMIT_ENABLED=true
```

## Database Setup

### PostgreSQL Configuration

#### Create Database

```bash
createdb userdb
```

#### Create User

```sql
CREATE USER userapi WITH PASSWORD 'secure-password';
GRANT ALL PRIVILEGES ON DATABASE userdb TO userapi;
```

#### Run Migrations

```bash
alembic upgrade head
```

#### Backup Database

```bash
pg_dump userdb > backup.sql
```

#### Restore Database

```bash
psql userdb < backup.sql
```

### Redis Configuration

#### Start Redis

```bash
redis-server
```

#### Secure Redis

Edit `/etc/redis/redis.conf`:

```conf
# Require password
requirepass your-secure-password

# Bind to localhost only (if on same server)
bind 127.0.0.1

# Disable dangerous commands
rename-command CONFIG ""
rename-command FLUSHALL ""
```

## Monitoring

### Health Checks

```bash
# API Health
curl http://localhost:8000/api/v1/health

# Database Connection
docker-compose exec postgres pg_isready

# Redis Connection
docker-compose exec redis redis-cli ping
```

### Logs

```bash
# Application logs
docker-compose logs -f api

# Database logs
docker-compose logs -f postgres

# Redis logs
docker-compose logs -f redis

# Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

### Metrics

Consider integrating:
- **Prometheus**: Metrics collection
- **Grafana**: Metrics visualization
- **Sentry**: Error tracking
- **New Relic**: APM

## Troubleshooting

### Common Issues

#### 1. Database Connection Error

```bash
# Check database is running
docker-compose ps postgres

# Check connection string
echo $DATABASE_URL

# Test connection
docker-compose exec postgres psql -U postgres
```

#### 2. Redis Connection Error

```bash
# Check Redis is running
docker-compose ps redis

# Test connection
docker-compose exec redis redis-cli ping
```

#### 3. Port Already in Use

```bash
# Find process using port
sudo lsof -i :8000

# Kill process
sudo kill -9 <PID>
```

#### 4. Migration Errors

```bash
# Check current revision
alembic current

# Downgrade if needed
alembic downgrade -1

# Upgrade again
alembic upgrade head
```

#### 5. Permission Errors

```bash
# Fix file permissions
sudo chown -R $USER:$USER .

# Fix Docker permissions
sudo usermod -aG docker $USER
```

### Performance Issues

#### Database Optimization

```sql
-- Analyze tables
ANALYZE users;

-- Reindex
REINDEX TABLE users;

-- Check slow queries
SELECT * FROM pg_stat_statements ORDER BY total_time DESC LIMIT 10;
```

#### Redis Optimization

```bash
# Check memory usage
redis-cli INFO memory

# Clear cache if needed
redis-cli FLUSHDB
```

## Backup and Recovery

### Automated Backups

Create backup script `/usr/local/bin/backup-userapi.sh`:

```bash
#!/bin/bash

BACKUP_DIR="/var/backups/userapi"
DATE=$(date +%Y%m%d_%H%M%S)

# Backup database
docker-compose exec -T postgres pg_dump -U postgres userdb > "$BACKUP_DIR/db_$DATE.sql"

# Backup Redis
docker-compose exec -T redis redis-cli SAVE
cp /var/lib/redis/dump.rdb "$BACKUP_DIR/redis_$DATE.rdb"

# Keep only last 7 days
find $BACKUP_DIR -name "*.sql" -mtime +7 -delete
find $BACKUP_DIR -name "*.rdb" -mtime +7 -delete
```

Schedule with cron:

```bash
# Edit crontab
crontab -e

# Add daily backup at 2 AM
0 2 * * * /usr/local/bin/backup-userapi.sh
```

## Scaling

### Horizontal Scaling

1. **Multiple API Instances**:

```yaml
# docker-compose.yml
services:
  api:
    deploy:
      replicas: 3
```

2. **Load Balancer**: Use Nginx or HAProxy

3. **Database Replication**: Set up read replicas

4. **Redis Cluster**: For distributed caching

### Vertical Scaling

- Increase container resources in docker-compose.yml
- Adjust PostgreSQL memory settings
- Increase Redis maxmemory

## Security Checklist

- [ ] Change all default passwords
- [ ] Use strong SECRET_KEY and ENCRYPTION_KEY
- [ ] Enable HTTPS/SSL
- [ ] Configure firewall (ufw, iptables)
- [ ] Disable DEBUG mode in production
- [ ] Set specific CORS origins
- [ ] Enable rate limiting
- [ ] Regular security updates
- [ ] Backup sensitive data
- [ ] Monitor logs for suspicious activity
- [ ] Use strong database passwords
- [ ] Secure Redis with password
- [ ] Implement IP whitelisting if needed

## Support

For deployment issues:
1. Check logs first
2. Review configuration
3. Test health endpoints
4. Open an issue on GitHub
