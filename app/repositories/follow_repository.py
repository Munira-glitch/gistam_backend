
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from app.models.follow import Follow
from app.models.user import User


class FollowRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_follow(self, follower_id: uuid.UUID, following_id: uuid.UUID) -> Follow | None:
        result = await self.db.execute(
            select(Follow).where(
                Follow.follower_id == follower_id,
                Follow.following_id == following_id
            )
        )
        return result.scalar_one_or_none()

    async def create(self, follow: Follow) -> Follow:
        self.db.add(follow)
        await self.db.commit()
        await self.db.refresh(follow)
        return follow

    async def delete(self, follow: Follow) -> None:
        await self.db.delete(follow)
        await self.db.commit()

    async def get_followers(self, user_id: uuid.UUID, page: int, page_size: int) -> tuple[list[User], int]:
        from sqlalchemy import func
        base = select(User).join(Follow, Follow.follower_id == User.id).where(
            Follow.following_id == user_id,
            Follow.is_accepted == True
        )
        count = await self.db.execute(select(func.count()).select_from(base.subquery()))
        total = count.scalar_one()

        offset = (page - 1) * page_size
        result = await self.db.execute(base.offset(offset).limit(page_size))
        return list(result.scalars().all()), total

    async def get_following(self, user_id: uuid.UUID, page: int, page_size: int) -> tuple[list[User], int]:
        from sqlalchemy import func
        base = select(User).join(Follow, Follow.following_id == User.id).where(
            Follow.follower_id == user_id,
            Follow.is_accepted == True
        )
        count = await self.db.execute(select(func.count()).select_from(base.subquery()))
        total = count.scalar_one()

        offset = (page - 1) * page_size
        result = await self.db.execute(base.offset(offset).limit(page_size))
        return list(result.scalars().all()), total