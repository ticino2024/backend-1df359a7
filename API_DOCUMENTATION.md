# API Documentation

## Base URL

```
Development: http://localhost:8000
Production: https://api.yourdomain.com
```

## Authentication

All protected endpoints require a JWT Bearer token in the Authorization header:

```
Authorization: Bearer <access_token>
```

## Response Format

### Success Response

```json
{
  "data": {},
  "message": "Success"
}
```

### Error Response

```json
{
  "detail": "Error message",
  "error_code": "ERROR_CODE",
  "timestamp": "2025-10-16T10:00:00Z"
}
```

## Endpoints

### Authentication

#### Register User

Register a new user account.

**Endpoint**: `POST /api/v1/auth/register`

**Request Body**:
```json
{
  "email": "user@example.com",
  "name": "John Doe",
  "password": "SecurePass123!"
}
```

**Password Requirements**:
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one digit
- At least one special character

**Response**: `201 Created`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Errors**:
- `409 Conflict`: User already exists
- `422 Unprocessable Entity`: Validation error

---

#### Login

Authenticate user and receive tokens.

**Endpoint**: `POST /api/v1/auth/login`

**Request Body**:
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

**Response**: `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Errors**:
- `401 Unauthorized`: Invalid credentials
- `403 Forbidden`: Account deactivated

---

#### Refresh Token

Get new access token using refresh token.

**Endpoint**: `POST /api/v1/auth/refresh`

**Request Body**:
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response**: `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Errors**:
- `401 Unauthorized`: Invalid or expired refresh token

---

#### Forgot Password

Request password reset link.

**Endpoint**: `POST /api/v1/auth/forgot-password`

**Request Body**:
```json
{
  "email": "user@example.com"
}
```

**Response**: `200 OK`
```json
{
  "message": "If the email exists, a password reset link has been sent",
  "reset_token": "abc123..."  // Only in development
}
```

---

#### Reset Password

Reset password using reset token.

**Endpoint**: `POST /api/v1/auth/reset-password`

**Request Body**:
```json
{
  "token": "abc123...",
  "new_password": "NewSecurePass123!"
}
```

**Response**: `200 OK`
```json
{
  "message": "Password reset successfully"
}
```

**Errors**:
- `400 Bad Request`: Invalid or expired token

---

### User Management

#### List Users

List all users with pagination (Admin only).

**Endpoint**: `GET /api/v1/users`

**Query Parameters**:
- `page` (integer, default: 1): Page number
- `size` (integer, default: 10, max: 100): Items per page
- `search` (string, optional): Search query

**Headers**:
```
Authorization: Bearer <admin_access_token>
```

**Response**: `200 OK`
```json
{
  "data": [
    {
      "id": "uuid",
      "email": "user@example.com",
      "name": "John Doe",
      "role": "user",
      "is_active": true,
      "email_verified": false,
      "created_at": "2025-10-16T10:00:00Z",
      "updated_at": "2025-10-16T10:00:00Z",
      "last_login": "2025-10-16T10:00:00Z"
    }
  ],
  "total": 100,
  "page": 1,
  "size": 10,
  "pages": 10
}
```

**Errors**:
- `401 Unauthorized`: Not authenticated
- `403 Forbidden`: Insufficient permissions

---

#### Get User by ID

Get user details by ID.

**Endpoint**: `GET /api/v1/users/{user_id}`

**Headers**:
```
Authorization: Bearer <access_token>
```

**Response**: `200 OK`
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "name": "John Doe",
  "role": "user",
  "is_active": true,
  "email_verified": false,
  "created_at": "2025-10-16T10:00:00Z",
  "updated_at": "2025-10-16T10:00:00Z",
  "last_login": "2025-10-16T10:00:00Z"
}
```

**Errors**:
- `401 Unauthorized`: Not authenticated
- `403 Forbidden`: Not authorized to view this user
- `404 Not Found`: User not found

---

#### Create User

Create a new user (Admin only).

**Endpoint**: `POST /api/v1/users`

**Headers**:
```
Authorization: Bearer <admin_access_token>
```

**Request Body**:
```json
{
  "email": "newuser@example.com",
  "name": "Jane Doe",
  "password": "SecurePass123!"
}
```

**Response**: `201 Created`
```json
{
  "id": "uuid",
  "email": "newuser@example.com",
  "name": "Jane Doe",
  "role": "user",
  "is_active": true,
  "email_verified": false,
  "created_at": "2025-10-16T10:00:00Z",
  "updated_at": null,
  "last_login": null
}
```

**Errors**:
- `401 Unauthorized`: Not authenticated
- `403 Forbidden`: Insufficient permissions
- `409 Conflict`: User already exists

---

#### Update User

Update user information.

**Endpoint**: `PUT /api/v1/users/{user_id}`

**Headers**:
```
Authorization: Bearer <access_token>
```

**Request Body**:
```json
{
  "email": "newemail@example.com",
  "name": "Updated Name"
}
```

**Response**: `200 OK`
```json
{
  "id": "uuid",
  "email": "newemail@example.com",
  "name": "Updated Name",
  "role": "user",
  "is_active": true,
  "email_verified": false,
  "created_at": "2025-10-16T10:00:00Z",
  "updated_at": "2025-10-16T11:00:00Z",
  "last_login": "2025-10-16T10:30:00Z"
}
```

**Errors**:
- `401 Unauthorized`: Not authenticated
- `403 Forbidden`: Not authorized to update this user
- `404 Not Found`: User not found
- `409 Conflict`: Email already in use

---

#### Delete User

Soft delete user (mark as inactive).

**Endpoint**: `DELETE /api/v1/users/{user_id}`

**Headers**:
```
Authorization: Bearer <admin_access_token>
```

**Response**: `204 No Content`

**Errors**:
- `401 Unauthorized`: Not authenticated
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: User not found

---

#### Search Users

Search users by name or email (Admin only).

**Endpoint**: `GET /api/v1/users/search`

**Query Parameters**:
- `q` (string, required): Search query
- `page` (integer, default: 1): Page number
- `size` (integer, default: 10, max: 100): Items per page

**Headers**:
```
Authorization: Bearer <admin_access_token>
```

**Response**: `200 OK`
```json
{
  "data": [
    {
      "id": "uuid",
      "email": "user@example.com",
      "name": "John Doe",
      "role": "user",
      "is_active": true,
      "email_verified": false,
      "created_at": "2025-10-16T10:00:00Z",
      "updated_at": "2025-10-16T10:00:00Z",
      "last_login": "2025-10-16T10:00:00Z"
    }
  ],
  "total": 5,
  "page": 1,
  "size": 10,
  "pages": 1
}
```

---

### Profile

#### Get Profile

Get current user's profile.

**Endpoint**: `GET /api/v1/profile`

**Headers**:
```
Authorization: Bearer <access_token>
```

**Response**: `200 OK`
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "name": "John Doe",
  "role": "user",
  "is_active": true,
  "email_verified": false,
  "created_at": "2025-10-16T10:00:00Z",
  "updated_at": "2025-10-16T10:00:00Z",
  "last_login": "2025-10-16T10:00:00Z"
}
```

**Errors**:
- `401 Unauthorized`: Not authenticated

---

#### Update Profile

Update current user's profile.

**Endpoint**: `PUT /api/v1/profile`

**Headers**:
```
Authorization: Bearer <access_token>
```

**Request Body**:
```json
{
  "name": "Updated Name"
}
```

**Response**: `200 OK`
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "name": "Updated Name",
  "role": "user",
  "is_active": true,
  "email_verified": false,
  "created_at": "2025-10-16T10:00:00Z",
  "updated_at": "2025-10-16T11:00:00Z",
  "last_login": "2025-10-16T10:30:00Z"
}
```

**Errors**:
- `401 Unauthorized`: Not authenticated
- `409 Conflict`: Email already in use (if updating email)

---

#### Upload Avatar

Upload profile avatar (placeholder).

**Endpoint**: `POST /api/v1/profile/avatar`

**Headers**:
```
Authorization: Bearer <access_token>
```

**Response**: `200 OK`
```json
{
  "message": "Avatar upload endpoint - not yet implemented",
  "user_id": "uuid"
}
```

---

### Health

#### Health Check

Check API health and dependencies.

**Endpoint**: `GET /api/v1/health`

**Response**: `200 OK`
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2025-10-16T10:00:00Z"
}
```

---

## Status Codes

- `200 OK`: Request successful
- `201 Created`: Resource created successfully
- `204 No Content`: Request successful, no content to return
- `400 Bad Request`: Invalid request data
- `401 Unauthorized`: Authentication required or failed
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `409 Conflict`: Resource conflict (duplicate)
- `422 Unprocessable Entity`: Validation error
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Server error

## Rate Limiting

Rate limiting is enabled by default:
- 60 requests per minute per IP address
- Rate limit info in response headers:
  - `X-RateLimit-Limit`: Request limit
  - `X-RateLimit-Remaining`: Remaining requests
  - `X-RateLimit-Reset`: Reset timestamp

## Pagination

List endpoints support pagination:

**Query Parameters**:
- `page`: Page number (starting from 1)
- `size`: Items per page (1-100, default: 10)

**Response**:
```json
{
  "data": [...],
  "total": 100,
  "page": 1,
  "size": 10,
  "pages": 10
}
```

## Error Codes

| Code | Description |
|------|-------------|
| VALIDATION_ERROR | Input validation failed |
| DATABASE_ERROR | Database operation failed |
| INTERNAL_ERROR | Unexpected server error |
| AUTHENTICATION_ERROR | Authentication failed |
| AUTHORIZATION_ERROR | Insufficient permissions |
| NOT_FOUND | Resource not found |
| CONFLICT | Resource conflict |

## Examples

### cURL Examples

#### Register

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "name": "John Doe",
    "password": "SecurePass123!"
  }'
```

#### Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!"
  }'
```

#### Get Profile

```bash
curl -X GET "http://localhost:8000/api/v1/profile" \
  -H "Authorization: Bearer <access_token>"
```

### Python Examples

```python
import requests

# Base URL
BASE_URL = "http://localhost:8000"

# Register
response = requests.post(
    f"{BASE_URL}/api/v1/auth/register",
    json={
        "email": "user@example.com",
        "name": "John Doe",
        "password": "SecurePass123!"
    }
)
tokens = response.json()

# Get Profile
headers = {"Authorization": f"Bearer {tokens['access_token']}"}
response = requests.get(f"{BASE_URL}/api/v1/profile", headers=headers)
profile = response.json()
print(profile)
```

### JavaScript Examples

```javascript
// Register
const response = await fetch('http://localhost:8000/api/v1/auth/register', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    email: 'user@example.com',
    name: 'John Doe',
    password: 'SecurePass123!',
  }),
});

const tokens = await response.json();

// Get Profile
const profileResponse = await fetch('http://localhost:8000/api/v1/profile', {
  headers: {
    'Authorization': `Bearer ${tokens.access_token}`,
  },
});

const profile = await profileResponse.json();
console.log(profile);
```

## Changelog

### Version 1.0.0 (2025-10-16)

- Initial release
- User authentication and registration
- User management endpoints
- Profile management
- Password reset functionality
- Role-based access control
- JWT authentication
- API documentation
