import redis.asyncio as redis
from app.config import settings

_redis_client = None


def get_redis():
    global _redis_client
    if _redis_client is None or _redis_client.connection_pool.connection_kwargs.get("loop") is None:
        _redis_client = redis.from_url(settings.redis_url, decode_responses=True)
    return _redis_client
