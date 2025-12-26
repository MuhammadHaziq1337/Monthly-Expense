import pytest
from httpx import AsyncClient
from unittest.mock import patch, AsyncMock
from datetime import datetime

from tests.conftest import MOCK_USER_ID
from schemas.category import CategoryResponse, CategoryListResponse
from core.exceptions import NotFoundError, ForbiddenError


class TestCategoriesEndpoints:
    """Test cases for categories endpoints."""

    # GET /categories tests
    @pytest.mark.asyncio
    async def test_get_categories_returns_200(self, client: AsyncClient, sample_category):
        """Test that GET /categories returns 200."""
        mock_response = CategoryListResponse(
            categories=[CategoryResponse(**sample_category)],
            total=1
        )
        
        with patch("api.categories.category_service.get_categories", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/categories")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_categories_returns_list(self, client: AsyncClient, sample_category):
        """Test that GET /categories returns a list of categories."""
        mock_response = CategoryListResponse(
            categories=[CategoryResponse(**sample_category)],
            total=1
        )
        
        with patch("api.categories.category_service.get_categories", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/categories")
            data = response.json()
            
            assert "categories" in data
            assert "total" in data
            assert isinstance(data["categories"], list)

    @pytest.mark.asyncio
    async def test_get_categories_filter_by_expense_type(self, client: AsyncClient, sample_category):
        """Test filtering categories by expense type."""
        mock_response = CategoryListResponse(
            categories=[CategoryResponse(**sample_category)],
            total=1
        )
        
        with patch("api.categories.category_service.get_categories", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/categories?transaction_type=expense")
            
            assert response.status_code == 200
            mock_get.assert_called_once_with(MOCK_USER_ID, "expense")

    @pytest.mark.asyncio
    async def test_get_categories_filter_by_income_type(self, client: AsyncClient, sample_category):
        """Test filtering categories by income type."""
        income_category = sample_category.copy()
        income_category["transaction_type"] = "income"
        
        mock_response = CategoryListResponse(
            categories=[CategoryResponse(**income_category)],
            total=1
        )
        
        with patch("api.categories.category_service.get_categories", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/categories?transaction_type=income")
            
            assert response.status_code == 200
            mock_get.assert_called_once_with(MOCK_USER_ID, "income")

    # GET /categories/{id} tests
    @pytest.mark.asyncio
    async def test_get_single_category_returns_200(self, client: AsyncClient, sample_category):
        """Test that GET /categories/{id} returns 200."""
        mock_category = CategoryResponse(**sample_category)
        
        with patch("api.categories.category_service.get_category", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_category
            
            response = await client.get("/api/v1/categories/cat-123")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_single_category_not_found(self, client: AsyncClient):
        """Test that GET /categories/{id} returns 404 for non-existent category."""
        with patch("api.categories.category_service.get_category", new_callable=AsyncMock) as mock_get:
            mock_get.side_effect = NotFoundError("Category")
            
            response = await client.get("/api/v1/categories/nonexistent")
            
            assert response.status_code == 404

    # POST /categories tests
    @pytest.mark.asyncio
    async def test_create_category_returns_201(self, client: AsyncClient, sample_category):
        """Test that POST /categories returns 201."""
        mock_category = CategoryResponse(**sample_category)
        
        with patch("api.categories.category_service.create_category", new_callable=AsyncMock) as mock_create:
            mock_create.return_value = mock_category
            
            response = await client.post(
                "/api/v1/categories",
                json={
                    "name": "Food & Dining",
                    "icon": "utensils",
                    "color": "#EF4444",
                    "type": "variable",
                    "transaction_type": "expense"
                }
            )
            
            assert response.status_code == 201

    @pytest.mark.asyncio
    async def test_create_category_with_defaults(self, client: AsyncClient, sample_category):
        """Test creating category with default values."""
        mock_category = CategoryResponse(**sample_category)
        
        with patch("api.categories.category_service.create_category", new_callable=AsyncMock) as mock_create:
            mock_create.return_value = mock_category
            
            response = await client.post(
                "/api/v1/categories",
                json={
                    "name": "Test Category",
                    "type": "fixed"
                }
            )
            
            assert response.status_code == 201

    @pytest.mark.asyncio
    async def test_create_category_missing_name(self, client: AsyncClient):
        """Test that POST /categories fails without name."""
        response = await client.post(
            "/api/v1/categories",
            json={
                "type": "variable"
            }
        )
        
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_category_invalid_type(self, client: AsyncClient):
        """Test that POST /categories fails with invalid type."""
        response = await client.post(
            "/api/v1/categories",
            json={
                "name": "Test",
                "type": "invalid"
            }
        )
        
        assert response.status_code == 422

    # PATCH /categories/{id} tests
    @pytest.mark.asyncio
    async def test_update_category_returns_200(self, client: AsyncClient, sample_category):
        """Test that PATCH /categories/{id} returns 200."""
        updated_category = sample_category.copy()
        updated_category["name"] = "Updated Name"
        mock_category = CategoryResponse(**updated_category)
        
        with patch("api.categories.category_service.update_category", new_callable=AsyncMock) as mock_update:
            mock_update.return_value = mock_category
            
            response = await client.patch(
                "/api/v1/categories/cat-123",
                json={"name": "Updated Name"}
            )
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_update_default_category_forbidden(self, client: AsyncClient):
        """Test that updating default category returns 403."""
        with patch("api.categories.category_service.update_category", new_callable=AsyncMock) as mock_update:
            mock_update.side_effect = ForbiddenError("Cannot modify default category")
            
            response = await client.patch(
                "/api/v1/categories/cat-123",
                json={"name": "New Name"}
            )
            
            assert response.status_code == 403

    # DELETE /categories/{id} tests
    @pytest.mark.asyncio
    async def test_delete_category_returns_204(self, client: AsyncClient):
        """Test that DELETE /categories/{id} returns 204."""
        with patch("api.categories.category_service.delete_category", new_callable=AsyncMock) as mock_delete:
            mock_delete.return_value = None
            
            response = await client.delete("/api/v1/categories/cat-123")
            
            assert response.status_code == 204

    @pytest.mark.asyncio
    async def test_delete_default_category_forbidden(self, client: AsyncClient):
        """Test that deleting default category returns 403."""
        with patch("api.categories.category_service.delete_category", new_callable=AsyncMock) as mock_delete:
            mock_delete.side_effect = ForbiddenError("Cannot delete default category")
            
            response = await client.delete("/api/v1/categories/cat-123")
            
            assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_delete_nonexistent_category(self, client: AsyncClient):
        """Test that DELETE /categories/{id} returns 404 for non-existent category."""
        with patch("api.categories.category_service.delete_category", new_callable=AsyncMock) as mock_delete:
            mock_delete.side_effect = NotFoundError("Category")
            
            response = await client.delete("/api/v1/categories/nonexistent")
            
            assert response.status_code == 404
