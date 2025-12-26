"""
Transaction service with optimized queries and cache invalidation.
"""
from supabase import Client
from datetime import date
from core.database import get_admin_db
from core.exceptions import NotFoundError, ForbiddenError
from core.cache import cache_manager
from schemas.transaction import (
    TransactionCreate,
    TransactionUpdate,
    TransactionResponse,
    TransactionListResponse
)


class TransactionService:
    def __init__(self):
        self.db: Client = get_admin_db()  # Use admin client to bypass RLS
        self.table = "transactions"
    
    def _invalidate_analytics_cache(self, user_id: str) -> None:
        """Invalidate analytics cache when transactions change."""
        prefixes = ["monthly_summary", "category_breakdown", "spending_trends", "overspent"]
        for prefix in prefixes:
            cache_manager.invalidate_prefix(f"{prefix}:{user_id[:8]}")

    async def get_transactions(
        self,
        user_id: str,
        page: int = 1,
        page_size: int = 20,
        category_id: str | None = None,
        type_filter: str | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        min_amount: float | None = None,
        max_amount: float | None = None
    ) -> TransactionListResponse:
        # Get total count first
        count_query = (
            self.db.table(self.table)
            .select("id", count="exact")
            .eq("user_id", user_id)
        )
        
        # Build main query with category join
        query = (
            self.db.table(self.table)
            .select(
                "*, categories(name, icon, color)"
            )
            .eq("user_id", user_id)
        )
        
        # Apply filters
        if category_id:
            query = query.eq("category_id", category_id)
            count_query = count_query.eq("category_id", category_id)
        
        if type_filter:
            query = query.eq("type", type_filter)
            count_query = count_query.eq("type", type_filter)
        
        if start_date:
            query = query.gte("transaction_date", start_date.isoformat())
            count_query = count_query.gte("transaction_date", start_date.isoformat())
        
        if end_date:
            query = query.lte("transaction_date", end_date.isoformat())
            count_query = count_query.lte("transaction_date", end_date.isoformat())
        
        if min_amount is not None:
            query = query.gte("amount", min_amount)
            count_query = count_query.gte("amount", min_amount)
        
        if max_amount is not None:
            query = query.lte("amount", max_amount)
            count_query = count_query.lte("amount", max_amount)
        
        # Get count
        count_response = count_query.execute()
        total = count_response.count or 0
        
        # Pagination
        offset = (page - 1) * page_size
        query = (
            query
            .order("transaction_date", desc=True)
            .order("created_at", desc=True)
            .range(offset, offset + page_size - 1)
        )
        
        response = query.execute()
        
        transactions = []
        for t in response.data:
            category = t.pop("categories", None)
            t["category_name"] = category["name"] if category else "Uncategorized"
            t["category_icon"] = category["icon"] if category else "help-circle"
            t["category_color"] = category["color"] if category else "#9CA3AF"
            transactions.append(TransactionResponse(**t))
        
        total_pages = (total + page_size - 1) // page_size if total > 0 else 1
        
        return TransactionListResponse(
            transactions=transactions,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )

    async def get_transaction(
        self, 
        transaction_id: str, 
        user_id: str
    ) -> TransactionResponse:
        response = (
            self.db.table(self.table)
            .select("*, categories(name, icon, color)")
            .eq("id", transaction_id)
            .single()
            .execute()
        )
        
        if not response.data:
            raise NotFoundError("Transaction")
        
        t = response.data
        
        if t["user_id"] != user_id:
            raise ForbiddenError("Cannot access this transaction")
        
        category = t.pop("categories", None)
        t["category_name"] = category["name"] if category else "Uncategorized"
        t["category_icon"] = category["icon"] if category else "help-circle"
        t["category_color"] = category["color"] if category else "#9CA3AF"
        
        return TransactionResponse(**t)

    async def create_transaction(
        self, 
        user_id: str, 
        data: TransactionCreate
    ) -> TransactionResponse:
        insert_data = data.model_dump()
        insert_data["user_id"] = user_id
        insert_data["transaction_date"] = data.transaction_date.isoformat()
        insert_data["amount"] = float(data.amount)
        
        response = (
            self.db.table(self.table)
            .insert(insert_data)
            .execute()
        )
        
        # Invalidate analytics cache
        self._invalidate_analytics_cache(user_id)
        
        return await self.get_transaction(response.data[0]["id"], user_id)

    async def update_transaction(
        self, 
        transaction_id: str, 
        user_id: str, 
        data: TransactionUpdate
    ) -> TransactionResponse:
        existing = await self.get_transaction(transaction_id, user_id)
        
        update_data = data.model_dump(exclude_unset=True)
        
        if not update_data:
            return existing
        
        if "transaction_date" in update_data and update_data["transaction_date"]:
            update_data["transaction_date"] = update_data["transaction_date"].isoformat()
        
        if "amount" in update_data and update_data["amount"]:
            update_data["amount"] = float(update_data["amount"])
        
        self.db.table(self.table).update(update_data).eq("id", transaction_id).execute()
        
        # Invalidate analytics cache
        self._invalidate_analytics_cache(user_id)
        
        return await self.get_transaction(transaction_id, user_id)

    async def delete_transaction(
        self, 
        transaction_id: str, 
        user_id: str
    ) -> None:
        await self.get_transaction(transaction_id, user_id)
        
        self.db.table(self.table).delete().eq("id", transaction_id).execute()
        
        # Invalidate analytics cache
        self._invalidate_analytics_cache(user_id)


transaction_service = TransactionService()
