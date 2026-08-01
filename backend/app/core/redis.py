import logging
from redis.asyncio import Redis

from app.shared.config.settings import settings

logger = logging.getLogger(__name__)

# Create async redis client - graceful fallback if Redis is unavailable
try:
    if settings.REDIS_URL:
        redis_client = Redis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            socket_timeout=2.0,
            socket_connect_timeout=2.0,
        )
    else:
        redis_client = Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            decode_responses=True,
            socket_timeout=2.0,
            socket_connect_timeout=2.0,
        )
except Exception as e:
    logger.warning(f"Redis client initialization failed: {e}. Token blacklisting disabled.")
    redis_client = None


class NullRedisClient:
    """Fallback no-op Redis client when Redis is unavailable."""
    async def setex(self, *args, **kwargs):
        pass
    
    async def get(self, key: str):
        return None
    
    async def delete(self, *args, **kwargs):
        pass


def get_redis():
    """Returns redis client or a null client if Redis is unavailable."""
    return redis_client if redis_client else NullRedisClient()
