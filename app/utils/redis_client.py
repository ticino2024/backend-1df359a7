"""Redis client for caching."""

import redis.asyncio as aioredis
from typing import Optional, Any
import json

from app.core.config import settings


class RedisClient:
    """Redis client for caching operations."""

    def __init__(self):
        """Initialize Redis client."""
        self.redis: Optional[aioredis.Redis] = None

    async def connect(self):
        """Connect to Redis."""
        self.redis = await aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )

    async def disconnect(self):
        """Disconnect from Redis."""
        if self.redis:
            await self.redis.close()

    async def get(self, key: str) -> Optional[Any]:
        """Get value from Redis."""
        if not self.redis:
            return None
        
        value = await self.redis.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return None

    async def set(self, key: str, value: Any, expire: int = 300) -> bool:
        """
        Set value in Redis.
        
        Args:
            key: Cache key
            value: Value to cache
            expire: Expiration time in seconds (default: 5 minutes)
        """
        if not self.redis:
            return False
        
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        
        await self.redis.set(key, value, ex=expire)
        return True

    async def delete(self, key: str) -> bool:
        """Delete key from Redis."""
        if not self.redis:
            return False
        
        await self.redis.delete(key)
        return True

    async def exists(self, key: str) -> bool:
        """Check if key exists in Redis."""
        if not self.redis:
            return False
        
        return await self.redis.exists(key) > 0

    async def increment(self, key: str, amount: int = 1) -> int:
        """Increment value in Redis."""
        if not self.redis:
            return 0
        
        return await self.redis.incr(key, amount)

    async def expire(self, key: str, seconds: int) -> bool:
        """Set expiration time for key."""
        if not self.redis:
            return False
        
        return await self.redis.expire(key, seconds)


# Global Redis client instance
redis_client = RedisClient()
