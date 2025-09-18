import pytest
import httpx
from app.cache import get_redis


@pytest.mark.asyncio
async def test_cache_integration():
    redis_client = get_redis()
    await redis_client.flushdb()

    async with httpx.AsyncClient(base_url="http://api:5050") as ac:
        resp = await ac.post("/shorten", json={"target_url": "https://example.org/"})
        assert resp.status_code == 200
        code = resp.json()["code"]

        resp1 = await ac.get(f"/{code}", follow_redirects=False)
        assert resp1.status_code == 307
        assert resp1.headers["location"] == "https://example.org/"

        cached = await redis_client.get(code)
        assert cached == "https://example.org/"
