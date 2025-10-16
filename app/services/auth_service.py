"""Authentication service."""

from typing import Dict, Any
from datetime import datetime, timedelta
from fastapi import HTTPException, status
import secrets

from app.core.security import create_access_token, create_refresh_token, verify_token
from app.core.config import settings


class AuthService:
    """Service for authentication-related operations."""

    @staticmethod
    def generate_tokens(user_id: str, user_role: str) -> Dict[str, str]:
        """Generate access and refresh tokens for a user."""
        access_token = create_access_token(data={"sub": user_id, "role": user_role})
        refresh_token = create_refresh_token(data={"sub": user_id, "role": user_role})
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }

    @staticmethod
    def verify_access_token(token: str) -> Dict[str, Any]:
        """Verify and decode access token."""
        return verify_token(token, token_type="access")

    @staticmethod
    def verify_refresh_token(token: str) -> Dict[str, Any]:
        """Verify and decode refresh token."""
        return verify_token(token, token_type="refresh")

    @staticmethod
    def refresh_tokens(refresh_token: str) -> Dict[str, str]:
        """Generate new tokens from refresh token."""
        payload = AuthService.verify_refresh_token(refresh_token)
        
        user_id = payload.get("sub")
        user_role = payload.get("role")
        
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload"
            )

        return AuthService.generate_tokens(user_id, user_role)

    @staticmethod
    def generate_password_reset_token() -> str:
        """Generate a secure password reset token."""
        return secrets.token_urlsafe(32)
