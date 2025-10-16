# User Management API

A comprehensive FastAPI-based user management system with authentication, authorization, and user profile management capabilities.

## Features

- ✅ **User Authentication**: JWT-based authentication with access and refresh tokens
- ✅ **User Registration**: Secure user registration with email and password
- ✅ **Password Management**: Password reset functionality with secure tokens
- ✅ **Role-Based Access Control**: Admin, User, and Moderator roles
- ✅ **User Management**: CRUD operations for user management
- ✅ **Profile Management**: User profile viewing and updating
- ✅ **Database**: PostgreSQL with SQLAlchemy ORM and async support
- ✅ **Caching**: Redis integration for caching and session storage
- ✅ **Security**: Bcrypt password hashing, JWT tokens, rate limiting
- ✅ **API Documentation**: Automatic OpenAPI/Swagger documentation
- ✅ **Testing**: Comprehensive test suite with pytest
- ✅ **Docker**: Containerized deployment with Docker Compose

## Tech Stack

- **Framework**: FastAPI 0.104+
- **Database**: PostgreSQL 15
- **Cache**: Redis 7
- **ORM**: SQLAlchemy 2.0 (async)
- **Migrations**: Alembic
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt
- **Testing**: pytest, pytest-asyncio
- **API Client**: httpx

## Project Structure

```
.
├── app/
│   ├── api/
│   │   ├── deps.py              # Dependency injection
│   │   └── routes/
│   │       └── v1/              # API v1 routes
│   │           ├── auth.py      # Authentication endpoints
│   │           ├── users.py     # User management endpoints
│   │           ├── profile.py   # Profile endpoints
│   │           └── health.py    # Health check endpoints
│   ├── core/
│   │   ├── config.py            # Configuration management
│   │   └── security.py          # Security utilities
│   ├── db/
│   │   ├── base.py              # Database base
│   │   ├── session.py           # Database session
│   │   └── models/
│   │       └── user.py          # User model
│   ├── schemas/
│   │   ├── common.py            # Common schemas
│   │   └── user.py              # User schemas
│   ├── services/
│   │   ├── auth_service.py      # Authentication service
│   │   └── user_service.py      # User service
│   ├── utils/
│   │   └── redis_client.py      # Redis client
│   └── main.py                  # Application entry point
├── alembic/                     # Database migrations
├── tests/                       # Test suite
├── docker-compose.yml           # Docker Compose configuration
├── Dockerfile                   # Docker image definition
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## Quick Start

### Using Docker (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd user-management-api
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   # Edit .env and update the SECRET_KEY and other settings
   ```

3. **Start the services**
   ```bash
   docker-compose up -d
   ```

4. **Access the API**
   - API: http://localhost:8000
   - Swagger Documentation: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Local Development

1. **Prerequisites**
   - Python 3.11+
   - PostgreSQL 15+
   - Redis 7+

2. **Install dependencies**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Set up environment**
   ```bash
   cp .env.example .env
   # Edit .env with your database and Redis URLs
   ```

4. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

5. **Start the development server**
   ```bash
   uvicorn app.main:app --reload
   ```

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login user |
| POST | `/api/v1/auth/refresh` | Refresh access token |
| POST | `/api/v1/auth/forgot-password` | Request password reset |
| POST | `/api/v1/auth/reset-password` | Reset password |

### User Management

| Method | Endpoint | Description | Authorization |
|--------|----------|-------------|---------------|
| GET | `/api/v1/users` | List users | Admin |
| POST | `/api/v1/users` | Create user | Admin |
| GET | `/api/v1/users/{user_id}` | Get user by ID | Owner/Admin |
| PUT | `/api/v1/users/{user_id}` | Update user | Owner/Admin |
| DELETE | `/api/v1/users/{user_id}` | Delete user | Admin |
| GET | `/api/v1/users/search` | Search users | Admin |

### Profile

| Method | Endpoint | Description | Authorization |
|--------|----------|-------------|---------------|
| GET | `/api/v1/profile` | Get current user profile | Authenticated |
| PUT | `/api/v1/profile` | Update current user profile | Authenticated |
| POST | `/api/v1/profile/avatar` | Upload avatar | Authenticated |

### Health

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/health` | Health check |

## Usage Examples

### Register a New User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "name": "John Doe",
    "password": "SecurePass123!"
  }'
```

### Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!"
  }'
```

### Get User Profile

```bash
curl -X GET "http://localhost:8000/api/v1/profile" \
  -H "Authorization: Bearer <your-access-token>"
```

## Testing

### Run All Tests

```bash
pytest
```

### Run with Coverage

```bash
pytest --cov=app --cov-report=html
```

### Run Specific Test File

```bash
pytest tests/integration/test_auth.py
```

## Database Migrations

### Create a New Migration

```bash
alembic revision --autogenerate -m "Description of changes"
```

### Apply Migrations

```bash
alembic upgrade head
```

### Rollback Migration

```bash
alembic downgrade -1
```

### View Migration History

```bash
alembic history
```

## Environment Variables

### Required Variables

- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `SECRET_KEY`: Secret key for JWT tokens (change in production!)

### Optional Variables

- `ENV`: Environment (development/production)
- `DEBUG`: Debug mode (True/False)
- `LOG_LEVEL`: Logging level (INFO/DEBUG/WARNING/ERROR)
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Access token expiration (default: 30)
- `REFRESH_TOKEN_EXPIRE_DAYS`: Refresh token expiration (default: 7)
- `ALLOWED_ORIGINS`: CORS allowed origins
- `RATE_LIMIT_ENABLED`: Enable rate limiting (True/False)
- `SMTP_*`: Email configuration for password reset

## Security Features

- **Password Hashing**: Bcrypt with salt
- **JWT Tokens**: Access and refresh tokens with expiration
- **Role-Based Access**: Admin, User, and Moderator roles
- **Input Validation**: Pydantic models with validators
- **SQL Injection Prevention**: SQLAlchemy ORM with parameterized queries
- **CORS Configuration**: Configurable allowed origins
- **Security Headers**: X-Frame-Options, X-Content-Type-Options, etc.
- **Rate Limiting**: Redis-based rate limiting (optional)
- **Soft Deletes**: User data preserved on deletion

## Performance

- **Async/Await**: Full async support with asyncio
- **Connection Pooling**: Database connection pooling
- **Redis Caching**: Cache frequently accessed data
- **Indexed Queries**: Database indexes on frequently queried fields
- **Pagination**: Efficient pagination for list endpoints

## Deployment

### Production Considerations

1. **Change SECRET_KEY**: Use a strong, random secret key
2. **Use HTTPS**: Enable SSL/TLS in production
3. **Set DEBUG=False**: Disable debug mode
4. **Configure CORS**: Set specific allowed origins
5. **Set up monitoring**: Use tools like Sentry, New Relic
6. **Database backups**: Regular automated backups
7. **Use environment variables**: Never commit secrets
8. **Rate limiting**: Enable rate limiting
9. **Health checks**: Configure health check endpoints
10. **Load balancing**: Use a load balancer for high availability

### Docker Deployment

```bash
# Build and start containers
docker-compose up -d --build

# View logs
docker-compose logs -f api

# Stop containers
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues, questions, or contributions, please open an issue on the repository.

## Acknowledgments

Built with:
- [FastAPI](https://fastapi.tiangolo.com/)
- [SQLAlchemy](https://www.sqlalchemy.org/)
- [PostgreSQL](https://www.postgresql.org/)
- [Redis](https://redis.io/)
- [Pydantic](https://pydantic-docs.helpmanual.io/)
