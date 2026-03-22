import pytest
from httpx import ASGITransport, AsyncClient

from app.core.security import create_refresh_token
from app.main import app


@pytest.mark.asyncio
async def test_refresh_token_endpoint():
    refresh = create_refresh_token({"sub": "test-user-id"})
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": refresh},
        )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_refresh_token_invalid():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": "invalid-token"},
        )
    assert response.status_code == 401
