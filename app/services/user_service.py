import uuid
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserUpdate, UserPublicResponse, UserPrivateResponse
from app.schemas.auth import ChangePasswordRequest
from app.models.user import User
from app.utils.security import verify_password, hash_password


class UserService:
    def __init__(self, db: AsyncSession):
        self.repo = UserRepository(db)

    async def get_profile(self, username: str, current_user: User | None) -> dict:
        user = await self.repo.get_by_username(username)
        if not user or user.deleted_at:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        follower_count = await self.repo.get_follower_count(user.id)
        following_count = await self.repo.get_following_count(user.id)

        is_own_profile = current_user and current_user.id == user.id
        schema = UserPrivateResponse if is_own_profile else UserPublicResponse
        profile = schema.model_validate(user)

        return {
            "user": profile,
            "follower_count": follower_count,
            "following_count": following_count,
            "is_own_profile": is_own_profile,
        }

    async def update_profile(self, current_user: User, data: UserUpdate) -> User:
        update_data = data.model_dump(exclude_none=True)
        if not update_data:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No fields to update")

        # handle notification_preferences separately — merge not replace
        if "notification_preferences" in update_data:
            prefs = update_data.pop("notification_preferences")
            existing = current_user.notification_preferences or {}
            update_data["notification_preferences"] = {**existing, **prefs}

        return await self.repo.update(current_user.id, update_data)

    async def change_password(self, current_user: User, data: ChangePasswordRequest) -> dict:
        if not verify_password(data.current_password, current_user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect"
            )
        await self.repo.update(current_user.id, {"password_hash": hash_password(data.new_password)})
        return {"message": "Password changed successfully"}

    async def delete_account(self, current_user: User) -> dict:
        await self.repo.delete(current_user)
        return {"message": "Account deactivated successfully"}

   
async def who_to_follow(self, current_user: User, limit: int = 5) -> dict:
    users = await self.repo.get_who_to_follow(current_user.id, limit)
    return {
        "users": [UserPublicResponse.model_validate(u) for u in users]
    }