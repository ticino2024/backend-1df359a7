"""User profile endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.user import UserResponse, ProfileUpdate
from app.services.user_service import UserService
from app.db.session import get_db
from app.db.models.user import User
from app.api.deps import get_current_active_user

router = APIRouter()


@router.get(
    "",
    response_model=UserResponse,
    summary="Get current user profile",
    description="Get the profile of the currently authenticated user",
    responses={
        200: {"description": "Profile retrieved successfully"},
        401: {"description": "Not authenticated"}
    }
)
async def get_profile(
    current_user: User = Depends(get_current_active_user)
) -> UserResponse:
    """
    Get current user profile.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        User profile
    """
    return UserResponse.model_validate(current_user)


@router.put(
    "",
    response_model=UserResponse,
    summary="Update current user profile",
    description="Update the profile of the currently authenticated user",
    responses={
        200: {"description": "Profile updated successfully"},
        401: {"description": "Not authenticated"},
        409: {"description": "Email already in use"}
    }
)
async def update_profile(
    profile_data: ProfileUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> UserResponse:
    """
    Update current user profile.
    
    Args:
        profile_data: Profile update data
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Updated user profile
    """
    user_service = UserService(db)
    
    # Convert ProfileUpdate to UserUpdate
    from app.schemas.user import UserUpdate
    user_data = UserUpdate(name=profile_data.name)
    
    user = await user_service.update_user(current_user.id, user_data)
    await db.commit()
    
    return UserResponse.model_validate(user)


@router.post(
    "/avatar",
    summary="Upload profile avatar",
    description="Upload a profile avatar image (placeholder endpoint)",
    responses={
        200: {"description": "Avatar uploaded successfully"},
        401: {"description": "Not authenticated"}
    }
)
async def upload_avatar(
    current_user: User = Depends(get_current_active_user)
) -> dict:
    """
    Upload profile avatar.
    
    This is a placeholder endpoint for avatar upload functionality.
    In production, you would implement file upload and storage here.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Success message
    """
    # TODO: Implement file upload logic
    # This would typically involve:
    # 1. Accept multipart/form-data file upload
    # 2. Validate file type and size
    # 3. Store file in cloud storage (S3, etc.)
    # 4. Update user's avatar URL in database
    
    return {
        "message": "Avatar upload endpoint - not yet implemented",
        "user_id": current_user.id
    }
