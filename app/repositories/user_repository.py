import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func
from app.models.user import User
from app.models.follow import Follow


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_by_username(self, username: str) -> User | None:
        result = await self.db.execute(select(User).where(User.username == username))
        return result.scalar_one_or_none()

    async def update(self, user_id: uuid.UUID, data: dict) -> User | None:
        await self.db.execute(
            update(User).where(User.id == user_id).values(**data)
        )
        await self.db.commit()
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def delete(self, user: User) -> None:
        from datetime import datetime
        await self.db.execute(
            update(User)
            .where(User.id == user.id)
            .values(is_active=False, deleted_at=datetime.utcnow())
        )
        await self.db.commit()

    async def get_follower_count(self, user_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count()).where(
                Follow.following_id == user_id,
                Follow.is_accepted == True
            )
        )
        return result.scalar_one()

    # ✅ FIXED: properly indented inside class
    async def get_who_to_follow(
        self,
        current_user_id: uuid.UUID,
        limit: int = 5
    ) -> list[User]:
        from sqlalchemy import not_

        already_following = (
            select(Follow.following_id)
            .where(Follow.follower_id == current_user_id)
            .scalar_subquery()
        )

        result = await self.db.execute(
            select(User)
            .where(
                User.id != current_user_id,
                User.is_active == True,
                User.is_suspended == False,
                User.deleted_at == None,
                User.id.not_in(already_following)
            )
            .order_by(User.is_verified.desc(), User.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    # ✅ FIXED: properly indented
    async def get_following_count(self, user_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count()).where(
                Follow.follower_id == user_id,
                Follow.is_accepted == True
            )
        )
        return result.scalar_one()