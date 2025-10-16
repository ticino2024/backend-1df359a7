"""Health check endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.schemas.common import HealthCheck
from app.db.session import get_db
from app.utils.redis_client import redis_client
from app.core.config import settings

router = APIRouter()


@router.get(
    "",
    response_model=HealthCheck,
    summary="Health check",
    description="Check if the API is running and healthy"
)
async def health_check(db: AsyncSession = Depends(get_db)) -> HealthCheck:
    """
    Health check endpoint.
    
    Returns:
        Health check response with service status
    """
    # Check database connection
    try:
        await db.execute(text("SELECT 1"))
        db_status = "healthy"
    except Exception:
        db_status = "unhealthy"
    
    # Check Redis connection
    try:
        await redis_client.redis.ping() if redis_client.redis else None
        redis_status = "healthy"
    except Exception:
        redis_status = "unhealthy"
    
    overall_status = "healthy" if db_status == "healthy" and redis_status == "healthy" else "degraded"
    
    return HealthCheck(
        status=overall_status,
        version=settings.VERSION
    )
