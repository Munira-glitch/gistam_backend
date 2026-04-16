import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func, and_
from sqlalchemy.orm import selectinload
from app.models.gist import Gist
from app.models.follow import Follow
from app.models.love import Love
from app.models.bookmark import Bookmark


class GistRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, gist: Gist) -> Gist:
        self.db.add(gist)
        await self.db.commit()
        await self.db.refresh(gist)
        # reload with user relationship
        result = await self.db.execute(
            select(Gist)
            .where(Gist.id == gist.id)
            .options(selectinload(Gist.user))
        )
        return result.scalar_one()

    async def get_by_id(self, gist_id: uuid.UUID) -> Gist | None:
        result = await self.db.execute(
            select(Gist)
            .where(Gist.id == gist_id, Gist.is_deleted == False)
            .options(selectinload(Gist.user))
        )
        return result.scalar_one_or_none()

    # app/repositories/gist_repository.py — add this method to GistRepository
async def get_comments(
    self,
    gist_id: uuid.UUID,
    page: int,
    page_size: int
) -> tuple[list[Gist], int]:
    from sqlalchemy import func
    base = (
        select(Gist)
        .where(
            Gist.parent_gist_id == gist_id,
            Gist.is_deleted == False,
            Gist.gist_type == "reply"
        )
        .options(selectinload(Gist.user))
        .order_by(Gist.created_at.asc())  # oldest first for comments
    )

    count_result = await self.db.execute(
        select(func.count()).select_from(base.subquery())
    )
    total = count_result.scalar_one()

    offset = (page - 1) * page_size
    result = await self.db.execute(base.offset(offset).limit(page_size))
    return list(result.scalars().all()), total

async def increment_comment_count(self, gist_id: uuid.UUID) -> None:
    await self.db.execute(
        update(Gist)
        .where(Gist.id == gist_id)
        .values(comment_count=Gist.comment_count + 1)
    )
    await self.db.commit()

async def decrement_comment_count(self, gist_id: uuid.UUID) -> None:
    await self.db.execute(
        update(Gist)
        .where(Gist.id == gist_id)
        .values(comment_count=Gist.comment_count - 1)
    )
    await self.db.commit()

    async def get_feed(
        self,
        user_id: uuid.UUID,
        page: int,
        page_size: int
    ) -> tuple[list[Gist], int]:
        # get ids of people the user follows
        following_subquery = (
            select(Follow.following_id)
            .where(
                Follow.follower_id == user_id,
                Follow.is_accepted == True
            )
            .scalar_subquery()
        )

        base_query = (
            select(Gist)
            .where(
                and_(
                    Gist.user_id.in_(following_subquery) | (Gist.user_id == user_id),
                    Gist.is_deleted == False,
                    Gist.visibility == "public",
                )
            )
            .options(selectinload(Gist.user))
            .order_by(Gist.created_at.desc())
        )

        # total count
        count_result = await self.db.execute(
            select(func.count()).select_from(base_query.subquery())
        )
        total = count_result.scalar_one()

        # paginated results
        offset = (page - 1) * page_size
        result = await self.db.execute(base_query.offset(offset).limit(page_size))
        gists = result.scalars().all()

        return list(gists), total

    async def get_user_gists(
        self,
        user_id: uuid.UUID,
        page: int,
        page_size: int
    ) -> tuple[list[Gist], int]:
        base_query = (
            select(Gist)
            .where(Gist.user_id == user_id, Gist.is_deleted == False)
            .options(selectinload(Gist.user))
            .order_by(Gist.created_at.desc())
        )

        count_result = await self.db.execute(
            select(func.count()).select_from(base_query.subquery())
        )
        total = count_result.scalar_one()

        offset = (page - 1) * page_size
        result = await self.db.execute(base_query.offset(offset).limit(page_size))
        return list(result.scalars().all()), total

    async def update(self, gist_id: uuid.UUID, data: dict) -> Gist | None:
        await self.db.execute(
            update(Gist).where(Gist.id == gist_id).values(**data, is_edited=True)
        )
        await self.db.commit()
        return await self.get_by_id(gist_id)

    async def soft_delete(self, gist_id: uuid.UUID) -> None:
        from datetime import datetime
        await self.db.execute(
            update(Gist)
            .where(Gist.id == gist_id)
            .values(is_deleted=True, deleted_at=datetime.utcnow())
        )
        await self.db.commit()

    async def get_user_love(self, user_id: uuid.UUID, gist_id: uuid.UUID) -> Love | None:
        result = await self.db.execute(
            select(Love).where(Love.user_id == user_id, Love.gist_id == gist_id)
        )
        return result.scalar_one_or_none()

    async def get_user_bookmark(self, user_id: uuid.UUID, gist_id: uuid.UUID) -> Bookmark | None:
        result = await self.db.execute(
            select(Bookmark).where(Bookmark.user_id == user_id, Bookmark.gist_id == gist_id)
        )
        return result.scalar_one_or_none()

    async def increment_view(self, gist_id: uuid.UUID) -> None:
        await self.db.execute(
            update(Gist)
            .where(Gist.id == gist_id)
            .values(view_count=Gist.view_count + 1)
        )
        await self.db.commit()