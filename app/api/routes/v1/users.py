"""User management endpoints."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
import math

from app.schemas.user import UserResponse, UserCreate, UserUpdate
from app.schemas.common import PaginatedResponse
from app.services.user_service import UserService
from app.db.session import get_db
from app.db.models.user import User, UserRole
from app.api.deps import get_current_active_user, require_admin

router = APIRouter()


@router.get(
    "",
    response_model=PaginatedResponse[UserResponse],
    summary="List users",
    description="List all users with pagination (admin only)",
    responses={
        200: {"description": "Users retrieved successfully"},
        403: {"description": "Insufficient permissions"}
    }
)
async def list_users(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    search: Optional[str] = Query(None, description="Search query"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
) -> PaginatedResponse[UserResponse]:
    """
    List users with pagination.
    
    Args:
        page: Page number
        size: Items per page
        search: Optional search query
        db: Database session
        current_user: Current authenticated admin user
        
    Returns:
        Paginated list of users
    """
    user_service = UserService(db)
    
    skip = (page - 1) * size
    users, total = await user_service.list_users(skip=skip, limit=size, search=search)
    
    pages = math.ceil(total / size) if total > 0 else 0
    
    return PaginatedResponse(
        data=[UserResponse.model_validate(user) for user in users],
        total=total,
        page=page,
        size=size,
        pages=pages
    )


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create user",
    description="Create a new user (admin only)",
    responses={
        201: {"description": "User created successfully"},
        403: {"description": "Insufficient permissions"},
        409: {"description": "User already exists"}
    }
)
async def create_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
) -> UserResponse:
    """
    Create a new user.
    
    Args:
        user_data: User creation data
        db: Database session
        current_user: Current authenticated admin user
        
    Returns:
        Created user
    """
    user_service = UserService(db)
    user = await user_service.create_user(user_data)
    await db.commit()
    
    return UserResponse.model_validate(user)


@router.get(
    "/search",
    response_model=PaginatedResponse[UserResponse],
    summary="Search users",
    description="Search users by name or email (admin only)",
    responses={
        200: {"description": "Search results"},
        403: {"description": "Insufficient permissions"}
    }
)
async def search_users(
    q: str = Query(..., min_length=1, description="Search query"),
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
) -> PaginatedResponse[UserResponse]:
    """
    Search users.
    
    Args:
        q: Search query
        page: Page number
        size: Items per page
        db: Database session
        current_user: Current authenticated admin user
        
    Returns:
        Paginated search results
    """
    user_service = UserService(db)
    
    skip = (page - 1) * size
    users, total = await user_service.list_users(skip=skip, limit=size, search=q)
    
    pages = math.ceil(total / size) if total > 0 else 0
    
    return PaginatedResponse(
        data=[UserResponse.model_validate(user) for user in users],
        total=total,
        page=page,
        size=size,
        pages=pages
    )


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID",
    description="Get user details by ID",
    responses={
        200: {"description": "User retrieved successfully"},
        404: {"description": "User not found"}
    }
)
async def get_user(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> UserResponse:
    """
    Get user by ID.
    
    Args:
        user_id: User ID
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        User details
    """
    # Users can only view their own profile unless they're admin
    if current_user.role != UserRole.ADMIN and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this user"
        )
    
    user_service = UserService(db)
    user = await user_service.get_user_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserResponse.model_validate(user)


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update user",
    description="Update user information",
    responses={
        200: {"description": "User updated successfully"},
        403: {"description": "Insufficient permissions"},
        404: {"description": "User not found"},
        409: {"description": "Email already in use"}
    }
)
async def update_user(
    user_id: str,
    user_data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> UserResponse:
    """
    Update user.
    
    Args:
        user_id: User ID
        user_data: User update data
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Updated user
    """
    # Users can only update their own profile unless they're admin
    if current_user.role != UserRole.ADMIN and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this user"
        )
    
    user_service = UserService(db)
    user = await user_service.update_user(user_id, user_data)
    await db.commit()
    
    return UserResponse.model_validate(user)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete user",
    description="Soft delete user (mark as inactive)",
    responses={
        204: {"description": "User deleted successfully"},
        403: {"description": "Insufficient permissions"},
        404: {"description": "User not found"}
    }
)
async def delete_user(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
) -> None:
    """
    Delete user (soft delete).
    
    Args:
        user_id: User ID
        db: Database session
        current_user: Current authenticated admin user
    """
    user_service = UserService(db)
    await user_service.delete_user(user_id)
    await db.commit()
