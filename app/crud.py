import random, string
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app import models, schemas
from app.cache import get_redis
from app.config import settings


async def get_url_by_code_cached(db: AsyncSession, code: str) -> models.URL | None:
    redis_client = get_redis()

    cached_url = await redis_client.get(code)
    if cached_url == "__404__":
        return None
    if cached_url:
        return models.URL(code=code, target_url=cached_url)

    result = await db.execute(select(models.URL).where(models.URL.code == code))
    db_url = result.scalar_one_or_none()

    if db_url:
        await redis_client.setex(code, settings.cache_expire_seconds, db_url.target_url)
    else:
        await redis_client.setex(code, settings.negative_cache_ttl, "__404__")

    return db_url


def generate_code(length: int = 5) -> str:
    alphabet = string.ascii_letters + string.digits
    return ''.join(random.choices(alphabet, k=length))


async def create_url(db: AsyncSession, url: schemas.URLCreate) -> models.URL:
    code = generate_code()

    result = await db.execute(select(models.URL).where(models.URL.code == code))
    while result.scalar():
        code = generate_code()
        result = await db.execute(select(models.URL).where(models.URL.code == code))

    db_url = models.URL(code=code, target_url=str(url.target_url))
    db.add(db_url)
    await db.commit()
    await db.refresh(db_url)
    return db_url


async def get_url_by_code(db: AsyncSession, code: str) -> models.URL | None:
    result = await db.execute(select(models.URL).where(models.URL.code == code))
    return result.scalar_one_or_none()
