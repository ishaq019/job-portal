
import redis.asyncio as redis
from app.core.config import settings
import logging
from typing import Any, Optional
import collections.abc

logger = logging.getLogger(__name__)

class RedisClient:
    """Redis client for caching and session management."""

    def __init__(self):
        self.redis_url = settings.REDIS_URL
        self._redis: Optional[redis.Redis] = None
    
    async def get_redis(self) -> redis.Redis:
        """Get Redis connection."""
        if self._redis is None:
            try:
                self._redis = redis.from_url(  # type: ignore
                    self.redis_url,
                    encoding="utf-8",
                    decode_responses=True
                )
            except Exception as e:
                logger.error(f"Failed to connect to Redis: {e}")
                raise
        return self._redis
    
    async def ping(self) -> Any:
        """Test Redis connection."""
        redis_conn: redis.Redis = await self.get_redis()
        return await redis_conn.ping()  # type: ignore
    
    async def set(self, key: str, value: str, expire: int | None = None):
        """Set a key-value pair in Redis."""
        redis_conn = await self.get_redis()
        if expire is not None:
            return await redis_conn.setex(key, expire, value)
        return await redis_conn.set(key, value)
    
    async def get(self, key: str):
        """Get a value from Redis."""
        redis_conn = await self.get_redis()
        return await redis_conn.get(key)
    
    async def delete(self, key: str):
        """Delete a key from Redis."""
        redis_conn = await self.get_redis()
        return await redis_conn.delete(key)
    
    async def exists(self, key: str):
        """Check if a key exists in Redis."""
        redis_conn = await self.get_redis()
        return await redis_conn.exists(key)
    
    async def expire(self, key: str, seconds: int):
        """Set expiration for a key."""
        redis_conn = await self.get_redis()
        return await redis_conn.expire(key, seconds)
    
    async def hset(self, name: str, key: str, value: str) -> int:
        """Set a hash field."""
        redis_conn = await self.get_redis()
        result = redis_conn.hset(name, key, value)  # type: ignore
        if isinstance(result, collections.abc.Awaitable):
            return await result
        return result
    
    async def hget(self, name: str, key: str):
        """Get a hash field."""
        redis_conn = await self.get_redis()
        result = redis_conn.hget(name, key)  # type: ignore
        if isinstance(result, collections.abc.Awaitable):
            return await result
        return result
    
    async def hgetall(self, name: str) -> dict[str, str]:
        redis_conn = await self.get_redis()
        result = await redis_conn.hgetall(name)  # type: ignore
        return dict(result) # pyright: ignore[reportUnknownArgumentType]
    
    async def close(self):
        """Close Redis connection."""
        if self._redis:
            await self._redis.close()

# Global Redis client instance
redis_client = RedisClient()
