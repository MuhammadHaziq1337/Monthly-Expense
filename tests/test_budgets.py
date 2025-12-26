import pytest
from httpx import AsyncClient
from unittest.mock import patch, AsyncMock
from datetime import date
from decimal import Decimal

from tests.conftest import MOCK_USER_ID
from schemas.budget import BudgetResponse, BudgetListResponse, BudgetVsActualResponse, BudgetVsActual
from core.exceptions import NotFoundError


class TestBudgetsEndpoints:
    """Test cases for budgets endpoints."""

    # GET /budgets tests
    @pytest.mark.asyncio
    async def test_get_budgets_returns_200(self, client: AsyncClient, sample_budget):
        """Test that GET /budgets returns 200."""
        mock_response = BudgetListResponse(
            budgets=[BudgetResponse(**sample_budget)],
            total=1,
            month=date(2024, 1, 1)
        )
        
        with patch("api.budgets.budget_service.get_budgets", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/budgets")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_budgets_for_specific_month(self, client: AsyncClient, sample_budget):
        """Test getting budgets for a specific month."""
        mock_response = BudgetListResponse(
            budgets=[BudgetResponse(**sample_budget)],
            total=1,
            month=date(2024, 1, 1)
        )
        
        with patch("api.budgets.budget_service.get_budgets", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/budgets?month=2024-01-01")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_budgets_returns_list_with_totals(self, client: AsyncClient, sample_budget):
        """Test that GET /budgets returns list with totals."""
        mock_response = BudgetListResponse(
            budgets=[BudgetResponse(**sample_budget)],
            total=1,
            month=date(2024, 1, 1)
        )
        
        with patch("api.budgets.budget_service.get_budgets", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/budgets")
            data = response.json()
            
            assert "budgets" in data
            assert "total" in data
            assert "month" in data
            assert isinstance(data["budgets"], list)

    # GET /budgets/vs-actual tests
    @pytest.mark.asyncio
    async def test_get_budget_vs_actual_returns_200(self, client: AsyncClient):
        """Test that GET /budgets/vs-actual returns 200."""
        mock_item = BudgetVsActual(
            category_id="cat-123",
            category_name="Food & Dining",
            icon="utensils",
            color="#EF4444",
            budget_amount=Decimal("500.00"),
            spent_amount=Decimal("350.00"),
            remaining=Decimal("150.00"),
            percentage_used=Decimal("70.00"),
            is_overspent=False
        )
        mock_response = BudgetVsActualResponse(
            month=date(2024, 1, 1),
            items=[mock_item],
            total_budgeted=Decimal("500.00"),
            total_spent=Decimal("350.00"),
            total_remaining=Decimal("150.00")
        )
        
        with patch("api.budgets.budget_service.get_budget_vs_actual", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/budgets/vs-actual")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_budget_vs_actual_returns_comparison(self, client: AsyncClient):
        """Test that GET /budgets/vs-actual returns comparison data."""
        mock_item = BudgetVsActual(
            category_id="cat-123",
            category_name="Food & Dining",
            icon="utensils",
            color="#EF4444",
            budget_amount=Decimal("500.00"),
            spent_amount=Decimal("350.00"),
            remaining=Decimal("150.00"),
            percentage_used=Decimal("70.00"),
            is_overspent=False
        )
        mock_response = BudgetVsActualResponse(
            month=date(2024, 1, 1),
            items=[mock_item],
            total_budgeted=Decimal("500.00"),
            total_spent=Decimal("350.00"),
            total_remaining=Decimal("150.00")
        )
        
        with patch("api.budgets.budget_service.get_budget_vs_actual", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/budgets/vs-actual")
            data = response.json()
            
            assert "items" in data
            assert "total_budgeted" in data
            assert "total_spent" in data
            assert "total_remaining" in data

    # GET /budgets/{id} tests
    @pytest.mark.asyncio
    async def test_get_single_budget_returns_200(self, client: AsyncClient, sample_budget):
        """Test that GET /budgets/{id} returns 200."""
        mock_budget = BudgetResponse(**sample_budget)
        
        with patch("api.budgets.budget_service.get_budget", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_budget
            
            response = await client.get("/api/v1/budgets/budget-123")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_single_budget_not_found(self, client: AsyncClient):
        """Test that GET /budgets/{id} returns 404 for non-existent budget."""
        with patch("api.budgets.budget_service.get_budget", new_callable=AsyncMock) as mock_get:
            mock_get.side_effect = NotFoundError("Budget")
            
            response = await client.get("/api/v1/budgets/nonexistent")
            
            assert response.status_code == 404

    # POST /budgets tests
    @pytest.mark.asyncio
    async def test_create_budget_returns_201(self, client: AsyncClient, sample_budget):
        """Test that POST /budgets returns 201."""
        mock_budget = BudgetResponse(**sample_budget)
        
        with patch("api.budgets.budget_service.create_or_update_budget", new_callable=AsyncMock) as mock_create:
            mock_create.return_value = mock_budget
            
            response = await client.post(
                "/api/v1/budgets",
                json={
                    "category_id": "cat-123",
                    "amount": 500.00,
                    "month": "2024-01-01"
                }
            )
            
            assert response.status_code == 201

    @pytest.mark.asyncio
    async def test_create_budget_missing_category(self, client: AsyncClient):
        """Test that POST /budgets fails without category_id."""
        response = await client.post(
            "/api/v1/budgets",
            json={
                "amount": 500.00,
                "month": "2024-01-01"
            }
        )
        
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_budget_negative_amount(self, client: AsyncClient):
        """Test that POST /budgets fails with negative amount."""
        response = await client.post(
            "/api/v1/budgets",
            json={
                "category_id": "cat-123",
                "amount": -100.00,
                "month": "2024-01-01"
            }
        )
        
        assert response.status_code == 422

    # PATCH /budgets/{id} tests
    @pytest.mark.asyncio
    async def test_update_budget_returns_200(self, client: AsyncClient, sample_budget):
        """Test that PATCH /budgets/{id} returns 200."""
        updated_budget = sample_budget.copy()
        updated_budget["amount"] = 600.00
        mock_budget = BudgetResponse(**updated_budget)
        
        with patch("api.budgets.budget_service.update_budget", new_callable=AsyncMock) as mock_update:
            mock_update.return_value = mock_budget
            
            response = await client.patch(
                "/api/v1/budgets/budget-123",
                json={"amount": 600.00}
            )
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_update_budget_not_found(self, client: AsyncClient):
        """Test that PATCH /budgets/{id} returns 404 for non-existent budget."""
        with patch("api.budgets.budget_service.update_budget", new_callable=AsyncMock) as mock_update:
            mock_update.side_effect = NotFoundError("Budget")
            
            response = await client.patch(
                "/api/v1/budgets/nonexistent",
                json={"amount": 600.00}
            )
            
            assert response.status_code == 404

    # DELETE /budgets/{id} tests
    @pytest.mark.asyncio
    async def test_delete_budget_returns_204(self, client: AsyncClient):
        """Test that DELETE /budgets/{id} returns 204."""
        with patch("api.budgets.budget_service.delete_budget", new_callable=AsyncMock) as mock_delete:
            mock_delete.return_value = None
            
            response = await client.delete("/api/v1/budgets/budget-123")
            
            assert response.status_code == 204

    @pytest.mark.asyncio
    async def test_delete_budget_not_found(self, client: AsyncClient):
        """Test that DELETE /budgets/{id} returns 404 for non-existent budget."""
        with patch("api.budgets.budget_service.delete_budget", new_callable=AsyncMock) as mock_delete:
            mock_delete.side_effect = NotFoundError("Budget")
            
            response = await client.delete("/api/v1/budgets/nonexistent")
            
            assert response.status_code == 404

    # POST /budgets/copy tests
    @pytest.mark.asyncio
    async def test_copy_budgets_returns_200(self, client: AsyncClient):
        """Test that POST /budgets/copy returns 200."""
        with patch("api.budgets.budget_service.copy_budgets", new_callable=AsyncMock) as mock_copy:
            mock_copy.return_value = 3
            
            response = await client.post(
                "/api/v1/budgets/copy",
                json={
                    "source_month": "2024-01-01",
                    "target_month": "2024-02-01"
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "copied" in data
            assert data["copied"] == 3

    @pytest.mark.asyncio
    async def test_copy_budgets_returns_zero_when_no_budgets(self, client: AsyncClient):
        """Test copying budgets when source month has no budgets."""
        with patch("api.budgets.budget_service.copy_budgets", new_callable=AsyncMock) as mock_copy:
            mock_copy.return_value = 0
            
            response = await client.post(
                "/api/v1/budgets/copy",
                json={
                    "source_month": "2024-01-01",
                    "target_month": "2024-02-01"
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["copied"] == 0
