"""
Analytics service with optimized queries and caching.
"""
from supabase import Client
from datetime import date
from dateutil.relativedelta import relativedelta
from decimal import Decimal
from typing import Optional
from core.database import get_admin_db
from core.cache import cached, cache_manager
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


class AnalyticsService:
    def __init__(self):
        self.db: Client = get_admin_db()  # Use admin client to bypass RLS

    @staticmethod
    def _get_month_start(d: date) -> date:
        return d.replace(day=1)
    
    @staticmethod
    def _parse_decimal(value) -> Decimal:
        """Safely parse a value to Decimal."""
        if value is None:
            return Decimal("0")
        return Decimal(str(value))

    @cached("monthly_summary", ttl=300)
    async def get_monthly_summary(
        self, 
        user_id: str, 
        month: date
    ) -> MonthlySummaryResponse:
        month_start = self._get_month_start(month)
        prev_month_start = month_start - relativedelta(months=1)
        
        # Batch query: Get both months in one request using OR filter
        response = (
            self.db.table("monthly_summary")
            .select("*")
            .eq("user_id", user_id)
            .or_(f"month.eq.{month_start.isoformat()},month.eq.{prev_month_start.isoformat()}")
            .execute()
        )
        
        # Parse results
        current_data = None
        previous_data = None
        
        for item in response.data:
            item_month = item["month"].split("T")[0] if "T" in str(item["month"]) else str(item["month"])
            if item_month == month_start.isoformat():
                current_data = item
            elif item_month == prev_month_start.isoformat():
                previous_data = item
        
        # Build current summary
        if current_data:
            current_summary = MonthlySummary(
                month=month_start,
                total_income=self._parse_decimal(current_data["total_income"]),
                total_expenses=self._parse_decimal(current_data["total_expenses"]),
                net_savings=self._parse_decimal(current_data["net_savings"]),
                savings_rate=self._parse_decimal(current_data.get("savings_rate", 0))
            )
        else:
            current_summary = MonthlySummary(
                month=month_start,
                total_income=Decimal("0"),
                total_expenses=Decimal("0"),
                net_savings=Decimal("0"),
                savings_rate=Decimal("0")
            )
        
        # Build previous summary and calculate changes
        previous_summary = None
        income_change = None
        expense_change = None
        
        if previous_data:
            previous_summary = MonthlySummary(
                month=prev_month_start,
                total_income=self._parse_decimal(previous_data["total_income"]),
                total_expenses=self._parse_decimal(previous_data["total_expenses"]),
                net_savings=self._parse_decimal(previous_data["net_savings"]),
                savings_rate=self._parse_decimal(previous_data.get("savings_rate", 0))
            )
            
            if previous_summary.total_income > 0:
                income_change = (
                    (current_summary.total_income - previous_summary.total_income) 
                    / previous_summary.total_income * 100
                ).quantize(Decimal("0.1"))
            
            if previous_summary.total_expenses > 0:
                expense_change = (
                    (current_summary.total_expenses - previous_summary.total_expenses) 
                    / previous_summary.total_expenses * 100
                ).quantize(Decimal("0.1"))
        
        return MonthlySummaryResponse(
            current_month=current_summary,
            previous_month=previous_summary,
            income_change_percent=income_change,
            expense_change_percent=expense_change
        )

    @cached("category_breakdown", ttl=300)
    async def get_category_breakdown(
        self, 
        user_id: str, 
        month: date,
        transaction_type: str = "expense"
    ) -> CategoryBreakdownResponse:
        month_start = self._get_month_start(month)
        
        response = (
            self.db.table("category_breakdown")
            .select("category_id,category_name,icon,color,total_amount,transaction_count")
            .eq("user_id", user_id)
            .eq("month", month_start.isoformat())
            .eq("transaction_type", transaction_type)
            .order("total_amount", desc=True)
            .limit(20)  # Limit results for performance
            .execute()
        )
        
        # Calculate total and percentages in a single pass
        items = []
        total = Decimal("0")
        
        # First pass: calculate total
        for item in response.data:
            total += self._parse_decimal(item["total_amount"])
        
        # Second pass: build items with percentages
        for item in response.data:
            amount = self._parse_decimal(item["total_amount"])
            percentage = (amount / total * 100).quantize(Decimal("0.1")) if total > 0 else Decimal("0")
            
            items.append(CategoryBreakdown(
                category_id=item["category_id"],
                category_name=item["category_name"],
                icon=item["icon"],
                color=item["color"],
                total_amount=amount,
                transaction_count=item["transaction_count"],
                percentage=percentage
            ))
        
        return CategoryBreakdownResponse(
            month=month_start,
            type=transaction_type,
            items=items,
            total=total
        )

    @cached("spending_trends", ttl=600)
    async def get_spending_trends(
        self, 
        user_id: str, 
        months: int = 6
    ) -> SpendingTrendResponse:
        end_month = self._get_month_start(date.today())
        start_month = end_month - relativedelta(months=months - 1)
        
        # Select only needed columns
        response = (
            self.db.table("monthly_summary")
            .select("month,total_income,total_expenses,net_savings")
            .eq("user_id", user_id)
            .gte("month", start_month.isoformat())
            .lte("month", end_month.isoformat())
            .order("month")
            .execute()
        )
        
        trends = [
            SpendingTrend(
                month=date.fromisoformat(item["month"].split("T")[0]),
                income=self._parse_decimal(item["total_income"]),
                expenses=self._parse_decimal(item["total_expenses"]),
                savings=self._parse_decimal(item["net_savings"])
            )
            for item in response.data
        ]
        
        return SpendingTrendResponse(
            trends=trends,
            months_count=len(trends)
        )

    @cached("overspent", ttl=300)
    async def get_overspent_categories(
        self, 
        user_id: str, 
        month: date
    ) -> list[OverspentCategory]:
        month_start = self._get_month_start(month)
        
        # Select only needed columns
        response = (
            self.db.table("budget_vs_actual")
            .select("category_name,icon,budget_amount,spent_amount")
            .eq("user_id", user_id)
            .eq("month", month_start.isoformat())
            .eq("is_overspent", True)
            .order("remaining")
            .limit(10)  # Limit for performance
            .execute()
        )
        
        return [
            OverspentCategory(
                category_name=item["category_name"],
                icon=item["icon"],
                budget_amount=self._parse_decimal(item["budget_amount"]),
                spent_amount=self._parse_decimal(item["spent_amount"]),
                overspent_by=self._parse_decimal(item["spent_amount"]) - self._parse_decimal(item["budget_amount"])
            )
            for item in response.data
        ]

    async def get_dashboard(
        self, 
        user_id: str
    ) -> DashboardResponse:
        """
        Optimized dashboard that leverages cached data.
        Individual methods are cached, so this aggregation benefits from cache hits.
        """
        today = date.today()
        month_start = self._get_month_start(today)
        
        # These calls benefit from caching
        summary_response = await self.get_monthly_summary(user_id, today)
        overspent = await self.get_overspent_categories(user_id, today)
        breakdown = await self.get_category_breakdown(user_id, today, "expense")
        
        # Get recent transaction count (lightweight query)
        count_response = (
            self.db.table("transactions")
            .select("id", count="exact")
            .eq("user_id", user_id)
            .gte("transaction_date", month_start.isoformat())
            .execute()
        )
        
        return DashboardResponse(
            summary=summary_response.current_month,
            overspent_categories=overspent,
            top_expenses=breakdown.items[:5],
            recent_transactions_count=count_response.count or 0
        )


analytics_service = AnalyticsService()
