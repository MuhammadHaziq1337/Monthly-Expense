"""
Category service with caching and optimized queries.
"""
from supabase import Client
from core.database import get_admin_db
from core.exceptions import NotFoundError, ConflictError, ForbiddenError
from core.cache import cached, cache_manager
from schemas.category import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
    CategoryListResponse
)


class CategoryService:
    def __init__(self):
        self.db: Client = get_admin_db()  # Use admin client to bypass RLS
        self.table = "categories"
    
    def _invalidate_user_cache(self, user_id: str) -> None:
        """Invalidate category cache for a user."""
        cache_manager.invalidate_prefix(f"categories:{user_id[:8]}")

    @cached("categories", ttl=600)  # 10 minutes cache
    async def get_categories(
        self, 
        user_id: str,
        transaction_type: str | None = None
    ) -> CategoryListResponse:
        # Select only needed columns
        query = (
            self.db.table(self.table)
            .select("id,user_id,name,icon,color,type,transaction_type,is_default,created_at")
            .eq("is_deleted", False)
            .or_(f"is_default.eq.true,user_id.eq.{user_id}")
            .order("is_default", desc=True)
            .order("name")
        )
        
        if transaction_type:
            query = query.or_(
                f"transaction_type.eq.{transaction_type},transaction_type.eq.both"
            )
        
        response = query.execute()
        
        categories = [CategoryResponse(**c) for c in response.data]
        
        return CategoryListResponse(
            categories=categories,
            total=len(categories)
        )

    async def get_category(
        self, 
        category_id: str, 
        user_id: str
    ) -> CategoryResponse:
        response = (
            self.db.table(self.table)
            .select("id,user_id,name,icon,color,type,transaction_type,is_default,created_at")
            .eq("id", category_id)
            .eq("is_deleted", False)
            .single()
            .execute()
        )
        
        if not response.data:
            raise NotFoundError("Category")
        
        category = response.data
        
        if not category["is_default"] and category["user_id"] != user_id:
            raise ForbiddenError("Cannot access this category")
        
        return CategoryResponse(**category)

    async def create_category(
        self, 
        user_id: str, 
        data: CategoryCreate
    ) -> CategoryResponse:
        insert_data = data.model_dump()
        insert_data["user_id"] = user_id
        insert_data["is_default"] = False
        
        try:
            response = (
                self.db.table(self.table)
                .insert(insert_data)
                .execute()
            )
        except Exception as e:
            error_msg = str(e).lower()
            if "already exists" in error_msg or "duplicate" in error_msg:
                raise ConflictError(f"Category '{data.name}' already exists")
            raise
        
        # Invalidate cache after creation
        self._invalidate_user_cache(user_id)
        
        return CategoryResponse(**response.data[0])

    async def update_category(
        self, 
        category_id: str, 
        user_id: str, 
        data: CategoryUpdate
    ) -> CategoryResponse:
        existing = await self.get_category(category_id, user_id)
        
        if existing.is_default:
            raise ForbiddenError("Cannot modify default categories")
        
        if existing.user_id != user_id:
            raise ForbiddenError("Cannot modify this category")
        
        update_data = data.model_dump(exclude_unset=True)
        
        if not update_data:
            return existing
        
        try:
            response = (
                self.db.table(self.table)
                .update(update_data)
                .eq("id", category_id)
                .execute()
            )
        except Exception as e:
            error_msg = str(e).lower()
            if "already exists" in error_msg or "duplicate" in error_msg:
                raise ConflictError(f"Category name already exists")
            raise
        
        # Invalidate cache after update
        self._invalidate_user_cache(user_id)
        
        return CategoryResponse(**response.data[0])

    async def delete_category(
        self, 
        category_id: str, 
        user_id: str
    ) -> None:
        existing = await self.get_category(category_id, user_id)
        
        if existing.is_default:
            raise ForbiddenError("Cannot delete default categories")
        
        if existing.user_id != user_id:
            raise ForbiddenError("Cannot delete this category")
        
        # Soft delete
        self.db.table(self.table).update(
            {"is_deleted": True}
        ).eq("id", category_id).execute()
        
        # Invalidate cache after deletion
        self._invalidate_user_cache(user_id)


category_service = CategoryService()
