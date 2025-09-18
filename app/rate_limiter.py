import time
from fastapi import Request, HTTPException
from app.cache import get_redis
from app.config import settings


async def rate_limiter(request: Request):
    redis_client = get_redis()
    ip = request.client.host
    key = f"rl:{ip}"

    current = await redis_client.get(key)
    if current is None:
        await redis_client.set(key, 1, ex=settings.window)
        return

    current = int(current)
    if current >= settings.rate_limit:
        raise HTTPException(status_code=429, detail="Too Many Requests")

    await redis_client.incr(key)
