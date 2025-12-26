from supabase import Client
from core.database import get_admin_db
from core.exceptions import NotFoundError
from schemas.profile import ProfileUpdate, ProfileResponse


class ProfileService:
    def __init__(self):
        self.db: Client = get_admin_db()  # Use admin client to bypass RLS
        self.table = "profiles"

    async def get_profile(self, user_id: str) -> ProfileResponse:
        response = (
            self.db.table(self.table)
            .select("*")
            .eq("id", user_id)
            .single()
            .execute()
        )
        
        if not response.data:
            raise NotFoundError("Profile")
        
        return ProfileResponse(**response.data)

    async def update_profile(
        self, 
        user_id: str, 
        data: ProfileUpdate
    ) -> ProfileResponse:
        update_data = data.model_dump(exclude_unset=True)
        
        if not update_data:
            return await self.get_profile(user_id)
        
        response = (
            self.db.table(self.table)
            .update(update_data)
            .eq("id", user_id)
            .execute()
        )
        
        if not response.data:
            raise NotFoundError("Profile")
        
        return ProfileResponse(**response.data[0])


profile_service = ProfileService()
