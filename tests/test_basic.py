import pytest
import httpx
from app.main import app


@pytest.mark.asyncio
async def test_shorten_and_redirect():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        # create
        resp = await ac.post("/shorten", json={"target_url": "https://example.com/"})
        assert resp.status_code == 200
        code = resp.json()["code"]

        # redirect
        resp2 = await ac.get(f"/{code}", follow_redirects=False)
        assert resp2.status_code == 307
        assert resp2.headers["location"] == "https://example.com/"
