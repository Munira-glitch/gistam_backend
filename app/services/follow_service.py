
import uuid
from app.tasks.notification_tasks import notify_follow
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.follow_repository import FollowRepository
from app.repositories.user_repository import UserRepository
from app.models.follow import Follow
from app.models.user import User
from app.schemas.follow import FollowersListResponse, FollowingListResponse
from app.schemas.user import UserPublicResponse


class FollowService:
    def __init__(self, db: AsyncSession):
        self.repo = FollowRepository(db)
        self.user_repo = UserRepository(db)

    async def follow(self, current_user: User, username: str) -> dict:
        target = await self.user_repo.get_by_username(username)
        if not target:
            raise HTTPException(status_code=404, detail="User not found")
        if target.id == current_user.id:
            raise HTTPException(status_code=400, detail="You cannot follow yourself")

        existing = await self.repo.get_follow(current_user.id, target.id)
        if existing:
            raise HTTPException(status_code=409, detail="Already following this user")

        # if target is private, follow is pending until accepted
        is_accepted = not target.is_private
        follow = Follow(
            id=uuid.uuid4(),
            follower_id=current_user.id,
            following_id=target.id,
            is_accepted=is_accepted,
        )
        await self.repo.create(follow)

        notify_follow.delay(
    recipient_id=str(target.id),
    actor_id=str(current_user.id),
    payload={
        "actor_username": current_user.username,
        "actor_display_name": current_user.display_name,
        "is_accepted": is_accepted
    }
)

        return {
            "message": "Follow request sent" if target.is_private else "Following successfully",
            "is_accepted": is_accepted
        }

    async def unfollow(self, current_user: User, username: str) -> dict:
        target = await self.user_repo.get_by_username(username)
        if not target:
            raise HTTPException(status_code=404, detail="User not found")

        follow = await self.repo.get_follow(current_user.id, target.id)
        if not follow:
            raise HTTPException(status_code=404, detail="You are not following this user")

        await self.repo.delete(follow)
        return {"message": "Unfollowed successfully"}

    async def get_followers(self, username: str, page: int, page_size: int) -> FollowersListResponse:
        user = await self.user_repo.get_by_username(username)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        users, total = await self.repo.get_followers(user.id, page, page_size)
        return FollowersListResponse(
            users=[UserPublicResponse.model_validate(u) for u in users],
            total=total
        )

    async def get_following(self, username: str, page: int, page_size: int) -> FollowingListResponse:
        user = await self.user_repo.get_by_username(username)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        users, total = await self.repo.get_following(user.id, page, page_size)
        return FollowingListResponse(
            users=[UserPublicResponse.model_validate(u) for u in users],
            total=total
        )