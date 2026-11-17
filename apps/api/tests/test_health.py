"""
Health and Infrastructure Tests for Phase P0.
Verifies /healthz, /readyz, X-Request-Id header, and error response contract.
"""

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.errors import NotFoundError
from app.main import app


@pytest.mark.asyncio
async def test_healthz():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/healthz")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "env" in data
        assert "X-Request-Id" in response.headers


@pytest.mark.asyncio
async def test_readyz():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/readyz")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ready"


@pytest.mark.asyncio
async def test_custom_request_id_propagated():
    custom_id = "test-request-id-12345"
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/healthz", headers={"X-Request-Id": custom_id})
        assert response.status_code == 200
        assert response.headers["X-Request-Id"] == custom_id


@pytest.mark.asyncio
async def test_standardized_error_format():
    # Dynamically mount a temporary route that raises APIError to test contract
    @app.get("/test-error-endpoint")
    async def throw_error():
        raise NotFoundError("Invoice was not found", details={"invoice_id": "inv_123"})

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/test-error-endpoint", headers={"X-Request-Id": "err-req-999"})
        assert response.status_code == 404
        data = response.json()
        assert "error" in data
        err = data["error"]
        assert err["code"] == "NOT_FOUND"
        assert err["message"] == "Invoice was not found"
        assert err["details"] == {"invoice_id": "inv_123"}
        assert err["request_id"] == "err-req-999"
