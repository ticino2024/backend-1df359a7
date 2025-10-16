"""Test user management endpoints."""

import pytest
from httpx import AsyncClient


class TestUserEndpoints:
    """Test user management endpoints."""

    async def test_get_user_by_id(self, client: AsyncClient, authenticated_user):
        """Test getting user by ID."""
        # Get profile first to get user ID
        profile_response = await client.get(
            "/api/v1/profile",
            headers=authenticated_user["headers"]
        )
        user_id = profile_response.json()["id"]
        
        # Get user by ID
        response = await client.get(
            f"/api/v1/users/{user_id}",
            headers=authenticated_user["headers"]
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == user_id
        assert data["email"] == authenticated_user["user_data"]["email"]

    async def test_get_other_user_as_non_admin(self, client: AsyncClient, authenticated_user):
        """Test getting other user as non-admin (should fail)."""
        response = await client.get(
            "/api/v1/users/other-user-id",
            headers=authenticated_user["headers"]
        )
        
        assert response.status_code == 403

    async def test_update_user(self, client: AsyncClient, authenticated_user):
        """Test updating user."""
        # Get user ID
        profile_response = await client.get(
            "/api/v1/profile",
            headers=authenticated_user["headers"]
        )
        user_id = profile_response.json()["id"]
        
        # Update user
        update_data = {"name": "Updated Name"}
        response = await client.put(
            f"/api/v1/users/{user_id}",
            json=update_data,
            headers=authenticated_user["headers"]
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Name"

    async def test_get_nonexistent_user(self, client: AsyncClient, authenticated_user):
        """Test getting non-existent user."""
        response = await client.get(
            "/api/v1/users/nonexistent-id",
            headers=authenticated_user["headers"]
        )
        
        assert response.status_code in [403, 404]


class TestProfileEndpoints:
    """Test profile endpoints."""

    async def test_get_profile(self, client: AsyncClient, authenticated_user):
        """Test getting current user profile."""
        response = await client.get(
            "/api/v1/profile",
            headers=authenticated_user["headers"]
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == authenticated_user["user_data"]["email"]
        assert data["name"] == authenticated_user["user_data"]["name"]
        assert "id" in data
        assert "created_at" in data

    async def test_update_profile(self, client: AsyncClient, authenticated_user):
        """Test updating current user profile."""
        update_data = {"name": "New Profile Name"}
        response = await client.put(
            "/api/v1/profile",
            json=update_data,
            headers=authenticated_user["headers"]
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "New Profile Name"

    async def test_get_profile_unauthenticated(self, client: AsyncClient):
        """Test getting profile without authentication."""
        response = await client.get("/api/v1/profile")
        
        assert response.status_code == 403  # No auth header


class TestHealthEndpoint:
    """Test health check endpoint."""

    async def test_health_check(self, client: AsyncClient):
        """Test health check endpoint."""
        response = await client.get("/api/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "version" in data
