# Quick Start Guide

Get up and running with the User Management API in 5 minutes!

## Prerequisites

Choose one of the following:

### Option 1: Docker (Recommended)
- Docker Desktop installed
- Docker Compose installed

### Option 2: Local Development
- Python 3.11+
- PostgreSQL 15+
- Redis 7+

## Quick Start with Docker (5 minutes)

### 1. Clone and Configure

```bash
# Clone the repository
git clone <repository-url>
cd user-management-api

# Create environment file
cp .env.example .env
```

### 2. Start Services

```bash
# Start all services (API, PostgreSQL, Redis)
docker-compose up -d

# View logs
docker-compose logs -f api
```

### 3. Test the API

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Access API documentation
open http://localhost:8000/docs
```

**That's it!** Your API is now running at `http://localhost:8000`

## Quick Start with Local Development (10 minutes)

### 1. Set Up Environment

```bash
# Clone the repository
git clone <repository-url>
cd user-management-api

# Run setup script
chmod +x setup.sh
./setup.sh

# Or manually:
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy and edit environment file
cp .env.example .env
nano .env  # Update DATABASE_URL and REDIS_URL
```

### 3. Start Dependencies

```bash
# Start PostgreSQL (if not running)
# On Mac: brew services start postgresql
# On Ubuntu: sudo systemctl start postgresql

# Start Redis (if not running)
# On Mac: brew services start redis
# On Ubuntu: sudo systemctl start redis
```

### 4. Set Up Database

```bash
# Create database
createdb userdb

# Run migrations
alembic upgrade head
```

### 5. Start API

```bash
# Development mode with auto-reload
uvicorn app.main:app --reload

# Or use make
make dev
```

**Your API is now running at** `http://localhost:8000`

## First API Call

### 1. Register a User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "name": "Admin User",
    "password": "SecurePass123!"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 2. Get Your Profile

```bash
# Save the access_token from above
export TOKEN="your-access-token-here"

curl -X GET "http://localhost:8000/api/v1/profile" \
  -H "Authorization: Bearer $TOKEN"
```

**Response:**
```json
{
  "id": "uuid",
  "email": "admin@example.com",
  "name": "Admin User",
  "role": "user",
  "is_active": true,
  "email_verified": false,
  "created_at": "2025-10-16T10:00:00Z",
  "updated_at": null,
  "last_login": "2025-10-16T10:00:00Z"
}
```

### 3. Update Your Profile

```bash
curl -X PUT "http://localhost:8000/api/v1/profile" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Updated Admin User"
  }'
```

## Explore the API

### Interactive Documentation

Visit these URLs in your browser:

- **Swagger UI**: http://localhost:8000/docs
  - Interactive API documentation
  - Try out endpoints directly
  - View request/response schemas

- **ReDoc**: http://localhost:8000/redoc
  - Alternative documentation format
  - Clean, organized view

### Key Endpoints

| Endpoint | Description |
|----------|-------------|
| `POST /api/v1/auth/register` | Register new user |
| `POST /api/v1/auth/login` | Login |
| `GET /api/v1/profile` | Get your profile |
| `PUT /api/v1/profile` | Update your profile |
| `GET /api/v1/users` | List users (admin) |
| `GET /api/v1/health` | Health check |

## Common Commands

### Docker

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down

# Rebuild after code changes
docker-compose up -d --build

# Run migrations
docker-compose exec api alembic upgrade head
```

### Local Development

```bash
# Start dev server
make dev
# or
uvicorn app.main:app --reload

# Run tests
make test
# or
pytest

# Run migrations
make migrate-up
# or
alembic upgrade head

# Create migration
alembic revision --autogenerate -m "Description"
```

## Testing

### Run Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=app --cov-report=html

# Specific test file
pytest tests/integration/test_auth.py

# Specific test
pytest tests/integration/test_auth.py::TestAuthEndpoints::test_register_user
```

### View Coverage Report

```bash
# Generate HTML coverage report
pytest --cov=app --cov-report=html

# Open in browser
open htmlcov/index.html
```

## Troubleshooting

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill process
kill -9 <PID>
```

### Database Connection Error

```bash
# Check PostgreSQL is running
# Docker:
docker-compose ps postgres

# Local:
pg_isready

# Check connection URL in .env
cat .env | grep DATABASE_URL
```

### Redis Connection Error

```bash
# Check Redis is running
# Docker:
docker-compose ps redis

# Local:
redis-cli ping
```

### Migration Errors

```bash
# Check current migration version
alembic current

# Downgrade one version
alembic downgrade -1

# Upgrade to latest
alembic upgrade head

# Reset database (WARNING: deletes all data)
alembic downgrade base
alembic upgrade head
```

## Next Steps

1. **Read the Documentation**:
   - [README.md](README.md) - Project overview
   - [API_DOCUMENTATION.md](API_DOCUMENTATION.md) - API reference
   - [ARCHITECTURE.md](ARCHITECTURE.md) - System architecture
   - [DEPLOYMENT.md](DEPLOYMENT.md) - Deployment guide

2. **Customize the Application**:
   - Update `.env` with your settings
   - Modify `app/core/config.py` for custom configuration
   - Add new endpoints in `app/api/routes/`
   - Add new models in `app/db/models/`

3. **Deploy to Production**:
   - Follow [DEPLOYMENT.md](DEPLOYMENT.md)
   - Set up SSL/TLS
   - Configure monitoring
   - Set up automated backups

## Need Help?

- 📖 [Full Documentation](README.md)
- 🐛 [Report Issues](https://github.com/your-repo/issues)
- 💬 [Discussions](https://github.com/your-repo/discussions)

## Quick Reference

### Environment Variables

```env
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/db
REDIS_URL=redis://host:6379/0
SECRET_KEY=your-secret-key
DEBUG=False
ENV=production
```

### Password Requirements

- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one digit
- At least one special character

### User Roles

- `user`: Standard user (default)
- `moderator`: Limited admin access
- `admin`: Full system access

### Default Ports

- API: 8000
- PostgreSQL: 5432
- Redis: 6379

---

**Happy coding!** 🚀
