import pytest
import httpx
from app.cache import get_redis


@pytest.mark.asyncio
async def test_rate_limit():
    redis_client = get_redis()
    await redis_client.flushdb()

    async with httpx.AsyncClient(base_url="http://api:5050") as ac:
        for i in range(10):
            resp = await ac.post("/shorten", json={"target_url": f"https://example.com/{i}"})
            assert resp.status_code == 200

        resp = await ac.post("/shorten", json={"target_url": "https://example.com/overflow"})
        assert resp.status_code == 429
