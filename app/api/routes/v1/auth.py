"""Authentication endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.user import (
    UserRegister,
    UserLogin,
    TokenResponse,
    TokenRefresh,
    PasswordReset,
    PasswordResetConfirm,
    UserResponse
)
from app.services.user_service import UserService
from app.services.auth_service import AuthService
from app.db.session import get_db
from app.utils.redis_client import redis_client

router = APIRouter()


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register new user",
    description="Register a new user account with email and password",
    responses={
        201: {"description": "User registered successfully"},
        409: {"description": "User already exists"}
    }
)
async def register(
    user_data: UserRegister,
    db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    """
    Register a new user.
    
    Args:
        user_data: User registration data
        db: Database session
        
    Returns:
        JWT tokens
    """
    user_service = UserService(db)
    
    # Create user
    user = await user_service.create_user(user_data)
    await db.commit()
    
    # Generate tokens
    tokens = AuthService.generate_tokens(user.id, user.role.value)
    
    return TokenResponse(**tokens)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login user",
    description="Authenticate user with email and password",
    responses={
        200: {"description": "Login successful"},
        401: {"description": "Invalid credentials"}
    }
)
async def login(
    login_data: UserLogin,
    db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    """
    Login user.
    
    Args:
        login_data: User login credentials
        db: Database session
        
    Returns:
        JWT tokens
    """
    user_service = UserService(db)
    
    # Authenticate user
    user = await user_service.authenticate_user(login_data.email, login_data.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    await db.commit()
    
    # Generate tokens
    tokens = AuthService.generate_tokens(user.id, user.role.value)
    
    return TokenResponse(**tokens)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh access token",
    description="Get new access token using refresh token",
    responses={
        200: {"description": "Token refreshed successfully"},
        401: {"description": "Invalid refresh token"}
    }
)
async def refresh_token(token_data: TokenRefresh) -> TokenResponse:
    """
    Refresh access token.
    
    Args:
        token_data: Refresh token data
        
    Returns:
        New JWT tokens
    """
    tokens = AuthService.refresh_tokens(token_data.refresh_token)
    return TokenResponse(**tokens)


@router.post(
    "/forgot-password",
    status_code=status.HTTP_200_OK,
    summary="Request password reset",
    description="Request password reset link via email",
    responses={
        200: {"description": "Password reset email sent"},
        404: {"description": "User not found"}
    }
)
async def forgot_password(
    reset_data: PasswordReset,
    db: AsyncSession = Depends(get_db)
) -> dict:
    """
    Request password reset.
    
    Args:
        reset_data: Password reset request data
        db: Database session
        
    Returns:
        Success message
    """
    user_service = UserService(db)
    
    # Get user by email
    user = await user_service.get_user_by_email(reset_data.email)
    
    if not user:
        # Don't reveal if user exists or not
        return {"message": "If the email exists, a password reset link has been sent"}
    
    # Generate reset token
    reset_token = AuthService.generate_password_reset_token()
    
    # Store token in Redis with 1 hour expiration
    await redis_client.set(f"password_reset:{reset_token}", user.id, expire=3600)
    
    # TODO: Send email with reset link
    # In production, you would send an email here
    # For now, we'll just return the token (remove this in production!)
    
    return {
        "message": "If the email exists, a password reset link has been sent",
        "reset_token": reset_token  # Remove this in production!
    }


@router.post(
    "/reset-password",
    status_code=status.HTTP_200_OK,
    summary="Reset password",
    description="Reset password using reset token",
    responses={
        200: {"description": "Password reset successfully"},
        400: {"description": "Invalid or expired token"}
    }
)
async def reset_password(
    reset_data: PasswordResetConfirm,
    db: AsyncSession = Depends(get_db)
) -> dict:
    """
    Reset password.
    
    Args:
        reset_data: Password reset confirmation data
        db: Database session
        
    Returns:
        Success message
    """
    # Get user ID from Redis
    user_id = await redis_client.get(f"password_reset:{reset_data.token}")
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )
    
    # Update password
    user_service = UserService(db)
    await user_service.update_password(user_id, reset_data.new_password)
    await db.commit()
    
    # Delete reset token
    await redis_client.delete(f"password_reset:{reset_data.token}")
    
    return {"message": "Password reset successfully"}
