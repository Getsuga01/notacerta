"""Health endpoint tests."""

import pytest
from httpx import AsyncClient

HTTP_OK = 200


@pytest.mark.asyncio
async def test_health_endpoint(async_client: AsyncClient):
    """Test that /health returns 200 with status ok."""
    response = await async_client.get("/health")
    assert response.status_code == HTTP_OK
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_readiness_endpoint(async_client: AsyncClient):
    """Test that /ready returns a response (ready or not ready depending on Redis availability)."""
    response = await async_client.get("/ready")
    assert response.status_code == HTTP_OK
    data = response.json()
    assert "status" in data
    assert data["status"] in ("ready", "not ready")
