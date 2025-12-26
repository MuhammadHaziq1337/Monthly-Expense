import pytest
from httpx import AsyncClient
from unittest.mock import patch, AsyncMock
from datetime import date
from decimal import Decimal

from tests.conftest import MOCK_USER_ID
from schemas.analytics import (
    MonthlySummary,
    MonthlySummaryResponse,
    CategoryBreakdown,
    CategoryBreakdownResponse,
    SpendingTrend,
    SpendingTrendResponse,
    OverspentCategory,
    DashboardResponse
)


class TestAnalyticsEndpoints:
    """Test cases for analytics endpoints."""

    # GET /analytics/dashboard tests
    @pytest.mark.asyncio
    async def test_get_dashboard_returns_200(self, client: AsyncClient):
        """Test that GET /analytics/dashboard returns 200."""
        mock_summary = MonthlySummary(
            month=date(2024, 1, 1),
            total_income=Decimal("5000.00"),
            total_expenses=Decimal("3500.00"),
            net_savings=Decimal("1500.00"),
            savings_rate=Decimal("30.00")
        )
        mock_response = DashboardResponse(
            summary=mock_summary,
            overspent_categories=[],
            top_expenses=[],
            recent_transactions_count=10
        )
        
        with patch("api.analytics.analytics_service.get_dashboard", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/analytics/dashboard")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_dashboard_returns_all_components(self, client: AsyncClient):
        """Test that dashboard returns all required components."""
        mock_summary = MonthlySummary(
            month=date(2024, 1, 1),
            total_income=Decimal("5000.00"),
            total_expenses=Decimal("3500.00"),
            net_savings=Decimal("1500.00"),
            savings_rate=Decimal("30.00")
        )
        mock_response = DashboardResponse(
            summary=mock_summary,
            overspent_categories=[],
            top_expenses=[],
            recent_transactions_count=10
        )
        
        with patch("api.analytics.analytics_service.get_dashboard", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/analytics/dashboard")
            data = response.json()
            
            assert "summary" in data
            assert "overspent_categories" in data
            assert "top_expenses" in data
            assert "recent_transactions_count" in data

    # GET /analytics/summary tests
    @pytest.mark.asyncio
    async def test_get_summary_returns_200(self, client: AsyncClient):
        """Test that GET /analytics/summary returns 200."""
        mock_summary = MonthlySummary(
            month=date(2024, 1, 1),
            total_income=Decimal("5000.00"),
            total_expenses=Decimal("3500.00"),
            net_savings=Decimal("1500.00"),
            savings_rate=Decimal("30.00")
        )
        mock_response = MonthlySummaryResponse(
            current_month=mock_summary,
            previous_month=None,
            income_change_percent=None,
            expense_change_percent=None
        )
        
        with patch("api.analytics.analytics_service.get_monthly_summary", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/analytics/summary")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_summary_for_specific_month(self, client: AsyncClient):
        """Test getting summary for a specific month."""
        mock_summary = MonthlySummary(
            month=date(2024, 1, 1),
            total_income=Decimal("5000.00"),
            total_expenses=Decimal("3500.00"),
            net_savings=Decimal("1500.00"),
            savings_rate=Decimal("30.00")
        )
        mock_response = MonthlySummaryResponse(
            current_month=mock_summary,
            previous_month=None,
            income_change_percent=None,
            expense_change_percent=None
        )
        
        with patch("api.analytics.analytics_service.get_monthly_summary", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/analytics/summary?month=2024-01-01")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_summary_with_previous_month_comparison(self, client: AsyncClient):
        """Test summary includes previous month comparison."""
        current = MonthlySummary(
            month=date(2024, 2, 1),
            total_income=Decimal("5000.00"),
            total_expenses=Decimal("3500.00"),
            net_savings=Decimal("1500.00"),
            savings_rate=Decimal("30.00")
        )
        previous = MonthlySummary(
            month=date(2024, 1, 1),
            total_income=Decimal("4500.00"),
            total_expenses=Decimal("3000.00"),
            net_savings=Decimal("1500.00"),
            savings_rate=Decimal("33.33")
        )
        mock_response = MonthlySummaryResponse(
            current_month=current,
            previous_month=previous,
            income_change_percent=Decimal("11.11"),
            expense_change_percent=Decimal("16.67")
        )
        
        with patch("api.analytics.analytics_service.get_monthly_summary", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/analytics/summary")
            data = response.json()
            
            assert "current_month" in data
            assert "previous_month" in data
            assert data["income_change_percent"] is not None

    # GET /analytics/breakdown tests
    @pytest.mark.asyncio
    async def test_get_breakdown_returns_200(self, client: AsyncClient):
        """Test that GET /analytics/breakdown returns 200."""
        mock_item = CategoryBreakdown(
            category_id="cat-123",
            category_name="Food & Dining",
            icon="utensils",
            color="#EF4444",
            total_amount=Decimal("500.00"),
            transaction_count=15,
            percentage=Decimal("25.00")
        )
        mock_response = CategoryBreakdownResponse(
            month=date(2024, 1, 1),
            type="expense",
            items=[mock_item],
            total=Decimal("2000.00")
        )
        
        with patch("api.analytics.analytics_service.get_category_breakdown", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/analytics/breakdown")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_breakdown_for_expenses(self, client: AsyncClient):
        """Test getting expense breakdown."""
        mock_item = CategoryBreakdown(
            category_id="cat-123",
            category_name="Food & Dining",
            icon="utensils",
            color="#EF4444",
            total_amount=Decimal("500.00"),
            transaction_count=15,
            percentage=Decimal("25.00")
        )
        mock_response = CategoryBreakdownResponse(
            month=date(2024, 1, 1),
            type="expense",
            items=[mock_item],
            total=Decimal("2000.00")
        )
        
        with patch("api.analytics.analytics_service.get_category_breakdown", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/analytics/breakdown?type=expense")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_breakdown_for_income(self, client: AsyncClient):
        """Test getting income breakdown."""
        mock_item = CategoryBreakdown(
            category_id="cat-456",
            category_name="Salary",
            icon="briefcase",
            color="#22C55E",
            total_amount=Decimal("5000.00"),
            transaction_count=1,
            percentage=Decimal("100.00")
        )
        mock_response = CategoryBreakdownResponse(
            month=date(2024, 1, 1),
            type="income",
            items=[mock_item],
            total=Decimal("5000.00")
        )
        
        with patch("api.analytics.analytics_service.get_category_breakdown", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/analytics/breakdown?type=income")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_breakdown_returns_category_details(self, client: AsyncClient):
        """Test that breakdown includes category details."""
        mock_item = CategoryBreakdown(
            category_id="cat-123",
            category_name="Food & Dining",
            icon="utensils",
            color="#EF4444",
            total_amount=Decimal("500.00"),
            transaction_count=15,
            percentage=Decimal("25.00")
        )
        mock_response = CategoryBreakdownResponse(
            month=date(2024, 1, 1),
            type="expense",
            items=[mock_item],
            total=Decimal("2000.00")
        )
        
        with patch("api.analytics.analytics_service.get_category_breakdown", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/analytics/breakdown")
            data = response.json()
            
            assert "items" in data
            assert len(data["items"]) > 0
            item = data["items"][0]
            assert "category_name" in item
            assert "total_amount" in item
            assert "percentage" in item

    # GET /analytics/trends tests
    @pytest.mark.asyncio
    async def test_get_trends_returns_200(self, client: AsyncClient):
        """Test that GET /analytics/trends returns 200."""
        mock_trend = SpendingTrend(
            month=date(2024, 1, 1),
            income=Decimal("5000.00"),
            expenses=Decimal("3500.00"),
            savings=Decimal("1500.00")
        )
        mock_response = SpendingTrendResponse(
            trends=[mock_trend],
            months_count=1
        )
        
        with patch("api.analytics.analytics_service.get_spending_trends", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/analytics/trends")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_trends_with_custom_months(self, client: AsyncClient):
        """Test getting trends for custom number of months."""
        trends = [
            SpendingTrend(
                month=date(2024, i, 1),
                income=Decimal("5000.00"),
                expenses=Decimal("3500.00"),
                savings=Decimal("1500.00")
            )
            for i in range(1, 4)
        ]
        mock_response = SpendingTrendResponse(
            trends=trends,
            months_count=3
        )
        
        with patch("api.analytics.analytics_service.get_spending_trends", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/analytics/trends?months=3")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_trends_returns_income_expense_savings(self, client: AsyncClient):
        """Test that trends include income, expense, and savings."""
        mock_trend = SpendingTrend(
            month=date(2024, 1, 1),
            income=Decimal("5000.00"),
            expenses=Decimal("3500.00"),
            savings=Decimal("1500.00")
        )
        mock_response = SpendingTrendResponse(
            trends=[mock_trend],
            months_count=1
        )
        
        with patch("api.analytics.analytics_service.get_spending_trends", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/analytics/trends")
            data = response.json()
            
            assert "trends" in data
            assert len(data["trends"]) > 0
            trend = data["trends"][0]
            assert "income" in trend
            assert "expenses" in trend
            assert "savings" in trend

    # GET /analytics/overspent tests
    @pytest.mark.asyncio
    async def test_get_overspent_returns_200(self, client: AsyncClient):
        """Test that GET /analytics/overspent returns 200."""
        with patch("api.analytics.analytics_service.get_overspent_categories", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = []
            
            response = await client.get("/api/v1/analytics/overspent")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_overspent_returns_list(self, client: AsyncClient):
        """Test that GET /analytics/overspent returns list of overspent categories."""
        mock_overspent = OverspentCategory(
            category_name="Food & Dining",
            icon="utensils",
            budget_amount=Decimal("500.00"),
            spent_amount=Decimal("650.00"),
            overspent_by=Decimal("150.00")
        )
        
        with patch("api.analytics.analytics_service.get_overspent_categories", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = [mock_overspent]
            
            response = await client.get("/api/v1/analytics/overspent")
            data = response.json()
            
            assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_overspent_for_specific_month(self, client: AsyncClient):
        """Test getting overspent categories for a specific month."""
        mock_overspent = OverspentCategory(
            category_name="Food & Dining",
            icon="utensils",
            budget_amount=Decimal("500.00"),
            spent_amount=Decimal("650.00"),
            overspent_by=Decimal("150.00")
        )
        
        with patch("api.analytics.analytics_service.get_overspent_categories", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = [mock_overspent]
            
            response = await client.get("/api/v1/analytics/overspent?month=2024-01-01")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_overspent_returns_empty_when_none(self, client: AsyncClient):
        """Test that overspent returns empty list when no categories are overspent."""
        with patch("api.analytics.analytics_service.get_overspent_categories", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = []
            
            response = await client.get("/api/v1/analytics/overspent")
            data = response.json()
            
            assert data == []

    @pytest.mark.asyncio
    async def test_get_overspent_category_details(self, client: AsyncClient):
        """Test that overspent includes category details and amounts."""
        mock_overspent = OverspentCategory(
            category_name="Food & Dining",
            icon="utensils",
            budget_amount=Decimal("500.00"),
            spent_amount=Decimal("650.00"),
            overspent_by=Decimal("150.00")
        )
        
        with patch("api.analytics.analytics_service.get_overspent_categories", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = [mock_overspent]
            
            response = await client.get("/api/v1/analytics/overspent")
            data = response.json()
            
            assert len(data) > 0
            item = data[0]
            assert "category_name" in item
            assert "budget_amount" in item
            assert "spent_amount" in item
            assert "overspent_by" in item
