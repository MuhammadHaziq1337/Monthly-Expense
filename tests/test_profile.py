import pytest
from httpx import AsyncClient
from unittest.mock import patch, AsyncMock
from datetime import datetime

from tests.conftest import MOCK_USER_ID, MOCK_USER_EMAIL
from schemas.profile import ProfileResponse


class TestProfileEndpoints:
    """Test cases for profile endpoints."""

    @pytest.mark.asyncio
    async def test_get_profile_returns_200(self, client: AsyncClient, sample_profile):
        """Test that GET /profile returns 200 with valid auth."""
        mock_profile = ProfileResponse(**sample_profile)
        
        with patch("api.profile.profile_service.get_profile", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_profile
            
            response = await client.get("/api/v1/profile")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_profile_returns_user_data(self, client: AsyncClient, sample_profile):
        """Test that GET /profile returns correct user data."""
        mock_profile = ProfileResponse(**sample_profile)
        
        with patch("api.profile.profile_service.get_profile", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_profile
            
            response = await client.get("/api/v1/profile")
            data = response.json()
            
            assert data["id"] == MOCK_USER_ID
            assert data["email"] == MOCK_USER_EMAIL
            assert "full_name" in data
            assert "monthly_salary" in data
            assert "currency" in data

    @pytest.mark.asyncio
    async def test_get_profile_not_found(self, client: AsyncClient):
        """Test that GET /profile returns 404 when profile doesn't exist."""
        from core.exceptions import NotFoundError
        
        with patch("api.profile.profile_service.get_profile", new_callable=AsyncMock) as mock_get:
            mock_get.side_effect = NotFoundError("Profile")
            
            response = await client.get("/api/v1/profile")
            
            assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_profile_returns_200(self, client: AsyncClient, sample_profile):
        """Test that PATCH /profile returns 200 with valid data."""
        mock_profile = ProfileResponse(**sample_profile)
        
        with patch("api.profile.profile_service.update_profile", new_callable=AsyncMock) as mock_update:
            mock_update.return_value = mock_profile
            
            response = await client.patch(
                "/api/v1/profile",
                json={"full_name": "Updated Name"}
            )
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_update_profile_with_all_fields(self, client: AsyncClient, sample_profile):
        """Test updating profile with all fields."""
        updated_profile = sample_profile.copy()
        updated_profile["full_name"] = "New Name"
        updated_profile["monthly_salary"] = 6000.00
        updated_profile["currency"] = "USD"
        
        mock_profile = ProfileResponse(**updated_profile)
        
        with patch("api.profile.profile_service.update_profile", new_callable=AsyncMock) as mock_update:
            mock_update.return_value = mock_profile
            
            response = await client.patch(
                "/api/v1/profile",
                json={
                    "full_name": "New Name",
                    "monthly_salary": 6000.00,
                    "currency": "USD"
                }
            )
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_update_profile_empty_body_returns_profile(self, client: AsyncClient, sample_profile):
        """Test that PATCH /profile with empty body returns current profile."""
        mock_profile = ProfileResponse(**sample_profile)
        
        with patch("api.profile.profile_service.update_profile", new_callable=AsyncMock) as mock_update:
            mock_update.return_value = mock_profile
            
            response = await client.patch("/api/v1/profile", json={})
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_update_profile_invalid_currency(self, client: AsyncClient):
        """Test that PATCH /profile rejects invalid currency length."""
        response = await client.patch(
            "/api/v1/profile",
            json={"currency": "TOOLONG"}
        )
        
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_update_profile_negative_salary(self, client: AsyncClient):
        """Test that PATCH /profile rejects negative salary."""
        response = await client.patch(
            "/api/v1/profile",
            json={"monthly_salary": -1000}
        )
        
        assert response.status_code == 422
