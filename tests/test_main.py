import asyncio

import httpx

from app.main import app



async def _get(path: str) -> httpx.Response:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        return await client.get(path)


def test_health_endpoint() -> None:
    response = asyncio.run(_get("/health"))

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_home_endpoint() -> None:
    response = asyncio.run(_get("/"))

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "Service Reliability Lab" in response.text
    assert 'href="/health"' in response.text
