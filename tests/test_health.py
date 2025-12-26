import pytest
from httpx import AsyncClient


class TestHealthEndpoint:
    """Test cases for health check endpoint."""

    @pytest.mark.asyncio
    async def test_health_check_returns_200(self, client: AsyncClient):
        """Test that health endpoint returns 200 status."""
        response = await client.get("/api/v1/health")
        
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_health_check_returns_healthy_status(self, client: AsyncClient):
        """Test that health endpoint returns healthy status."""
        response = await client.get("/api/v1/health")
        data = response.json()
        
        assert data["status"] == "healthy"

    @pytest.mark.asyncio
    async def test_health_check_returns_timestamp(self, client: AsyncClient):
        """Test that health endpoint returns timestamp."""
        response = await client.get("/api/v1/health")
        data = response.json()
        
        assert "timestamp" in data
        assert data["timestamp"] is not None


class TestRootEndpoint:
    """Test cases for root endpoint."""

    @pytest.mark.asyncio
    async def test_root_returns_200(self, client: AsyncClient):
        """Test that root endpoint returns 200 status."""
        response = await client.get("/")
        
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_root_returns_api_info(self, client: AsyncClient):
        """Test that root endpoint returns API info."""
        response = await client.get("/")
        data = response.json()
        
        assert data["name"] == "Budget Tracker API"
        assert "version" in data
        assert "docs" in data
