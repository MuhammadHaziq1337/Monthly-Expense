from supabase import Client
from datetime import date
from decimal import Decimal
from core.database import get_admin_db
from core.exceptions import NotFoundError, ForbiddenError, ConflictError
from schemas.budget import (
    BudgetCreate,
    BudgetUpdate,
    BudgetResponse,
    BudgetListResponse,
    BudgetVsActual,
    BudgetVsActualResponse
)


class BudgetService:
    def __init__(self):
        self.db: Client = get_admin_db()  # Use admin client to bypass RLS
        self.table = "budgets"

    def _get_month_start(self, d: date) -> date:
        return d.replace(day=1)

    async def get_budgets(
        self, 
        user_id: str, 
        month: date
    ) -> BudgetListResponse:
        month_start = self._get_month_start(month)
        
        response = (
            self.db.table(self.table)
            .select("*, categories(name, icon, color)")
            .eq("user_id", user_id)
            .eq("month", month_start.isoformat())
            .order("created_at")
            .execute()
        )
        
        budgets = []
        for b in response.data:
            category = b.pop("categories", None)
            b["category_name"] = category["name"] if category else None
            b["category_icon"] = category["icon"] if category else None
            b["category_color"] = category["color"] if category else None
            budgets.append(BudgetResponse(**b))
        
        return BudgetListResponse(
            budgets=budgets,
            total=len(budgets),
            month=month_start
        )

    async def get_budget(
        self, 
        budget_id: str, 
        user_id: str
    ) -> BudgetResponse:
        response = (
            self.db.table(self.table)
            .select("*, categories(name, icon, color)")
            .eq("id", budget_id)
            .single()
            .execute()
        )
        
        if not response.data:
            raise NotFoundError("Budget")
        
        b = response.data
        
        if b["user_id"] != user_id:
            raise ForbiddenError("Cannot access this budget")
        
        category = b.pop("categories", None)
        b["category_name"] = category["name"] if category else None
        b["category_icon"] = category["icon"] if category else None
        b["category_color"] = category["color"] if category else None
        
        return BudgetResponse(**b)

    async def create_or_update_budget(
        self, 
        user_id: str, 
        data: BudgetCreate
    ) -> BudgetResponse:
        month_start = self._get_month_start(data.month)
        
        # Check if budget exists for this category/month
        existing = (
            self.db.table(self.table)
            .select("id")
            .eq("user_id", user_id)
            .eq("category_id", data.category_id)
            .eq("month", month_start.isoformat())
            .execute()
        )
        
        if existing.data:
            # Update existing
            response = (
                self.db.table(self.table)
                .update({"amount": float(data.amount)})
                .eq("id", existing.data[0]["id"])
                .execute()
            )
            budget_id = existing.data[0]["id"]
        else:
            # Create new
            insert_data = {
                "user_id": user_id,
                "category_id": data.category_id,
                "amount": float(data.amount),
                "month": month_start.isoformat()
            }
            response = (
                self.db.table(self.table)
                .insert(insert_data)
                .execute()
            )
            budget_id = response.data[0]["id"]
        
        return await self.get_budget(budget_id, user_id)

    async def update_budget(
        self, 
        budget_id: str, 
        user_id: str, 
        data: BudgetUpdate
    ) -> BudgetResponse:
        await self.get_budget(budget_id, user_id)
        
        self.db.table(self.table).update(
            {"amount": float(data.amount)}
        ).eq("id", budget_id).execute()
        
        return await self.get_budget(budget_id, user_id)

    async def delete_budget(
        self, 
        budget_id: str, 
        user_id: str
    ) -> None:
        await self.get_budget(budget_id, user_id)
        
        self.db.table(self.table).delete().eq("id", budget_id).execute()

    async def get_budget_vs_actual(
        self, 
        user_id: str, 
        month: date
    ) -> BudgetVsActualResponse:
        month_start = self._get_month_start(month)
        
        response = (
            self.db.table("budget_vs_actual")
            .select("*")
            .eq("user_id", user_id)
            .eq("month", month_start.isoformat())
            .execute()
        )
        
        items = [BudgetVsActual(**item) for item in response.data]
        
        total_budgeted = sum(item.budget_amount for item in items)
        total_spent = sum(item.spent_amount for item in items)
        total_remaining = sum(item.remaining for item in items)
        
        return BudgetVsActualResponse(
            month=month_start,
            items=items,
            total_budgeted=total_budgeted,
            total_spent=total_spent,
            total_remaining=total_remaining
        )

    async def copy_budgets(
        self, 
        user_id: str, 
        source_month: date, 
        target_month: date
    ) -> int:
        source_start = self._get_month_start(source_month)
        target_start = self._get_month_start(target_month)
        
        # Get source budgets
        source_budgets = (
            self.db.table(self.table)
            .select("category_id, amount")
            .eq("user_id", user_id)
            .eq("month", source_start.isoformat())
            .execute()
        )
        
        if not source_budgets.data:
            return 0
        
        copied = 0
        for budget in source_budgets.data:
            # Check if already exists
            existing = (
                self.db.table(self.table)
                .select("id")
                .eq("user_id", user_id)
                .eq("category_id", budget["category_id"])
                .eq("month", target_start.isoformat())
                .execute()
            )
            
            if not existing.data:
                self.db.table(self.table).insert({
                    "user_id": user_id,
                    "category_id": budget["category_id"],
                    "amount": budget["amount"],
                    "month": target_start.isoformat()
                }).execute()
                copied += 1
        
        return copied


budget_service = BudgetService()
