"""Test authentication endpoints."""

import pytest
from httpx import AsyncClient


class TestAuthEndpoints:
    """Test authentication endpoints."""

    async def test_register_user(self, client: AsyncClient, test_user_data):
        """Test user registration."""
        response = await client.post("/api/v1/auth/register", json=test_user_data)
        
        assert response.status_code == 201
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    async def test_register_duplicate_email(self, client: AsyncClient, test_user_data):
        """Test registration with duplicate email."""
        # Register first user
        await client.post("/api/v1/auth/register", json=test_user_data)
        
        # Try to register with same email
        response = await client.post("/api/v1/auth/register", json=test_user_data)
        
        assert response.status_code == 409

    async def test_register_invalid_password(self, client: AsyncClient):
        """Test registration with invalid password."""
        user_data = {
            "email": "test@example.com",
            "name": "Test User",
            "password": "weak"  # Too weak
        }
        
        response = await client.post("/api/v1/auth/register", json=user_data)
        assert response.status_code == 422

    async def test_login_success(self, client: AsyncClient, test_user_data):
        """Test successful login."""
        # Register user first
        await client.post("/api/v1/auth/register", json=test_user_data)
        
        # Login
        login_data = {
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        }
        response = await client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data

    async def test_login_wrong_password(self, client: AsyncClient, test_user_data):
        """Test login with wrong password."""
        # Register user first
        await client.post("/api/v1/auth/register", json=test_user_data)
        
        # Try to login with wrong password
        login_data = {
            "email": test_user_data["email"],
            "password": "WrongPassword123!"
        }
        response = await client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == 401

    async def test_login_nonexistent_user(self, client: AsyncClient):
        """Test login with non-existent user."""
        login_data = {
            "email": "nonexistent@example.com",
            "password": "Password123!"
        }
        response = await client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == 401

    async def test_refresh_token(self, client: AsyncClient, test_user_data):
        """Test token refresh."""
        # Register and get tokens
        register_response = await client.post("/api/v1/auth/register", json=test_user_data)
        tokens = register_response.json()
        
        # Refresh token
        refresh_data = {"refresh_token": tokens["refresh_token"]}
        response = await client.post("/api/v1/auth/refresh", json=refresh_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data

    async def test_forgot_password(self, client: AsyncClient, test_user_data):
        """Test forgot password request."""
        # Register user first
        await client.post("/api/v1/auth/register", json=test_user_data)
        
        # Request password reset
        reset_data = {"email": test_user_data["email"]}
        response = await client.post("/api/v1/auth/forgot-password", json=reset_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data

    async def test_reset_password(self, client: AsyncClient, test_user_data):
        """Test password reset."""
        # Register user first
        await client.post("/api/v1/auth/register", json=test_user_data)
        
        # Request password reset
        reset_data = {"email": test_user_data["email"]}
        forgot_response = await client.post("/api/v1/auth/forgot-password", json=reset_data)
        reset_token = forgot_response.json()["reset_token"]
        
        # Reset password
        new_password_data = {
            "token": reset_token,
            "new_password": "NewPassword123!"
        }
        response = await client.post("/api/v1/auth/reset-password", json=new_password_data)
        
        assert response.status_code == 200

        # Try to login with new password
        login_data = {
            "email": test_user_data["email"],
            "password": "NewPassword123!"
        }
        login_response = await client.post("/api/v1/auth/login", json=login_data)
        assert login_response.status_code == 200
