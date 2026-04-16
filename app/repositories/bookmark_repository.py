
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.bookmark import Bookmark
from app.models.gist import Gist
from sqlalchemy.orm import selectinload


class BookmarkRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, user_id: uuid.UUID, gist_id: uuid.UUID) -> Bookmark | None:
        result = await self.db.execute(
            select(Bookmark).where(
                Bookmark.user_id == user_id,
                Bookmark.gist_id == gist_id
            )
        )
        return result.scalar_one_or_none()

    async def create(self, bookmark: Bookmark) -> Bookmark:
        self.db.add(bookmark)
        await self.db.commit()
        await self.db.refresh(bookmark)
        return bookmark

    async def delete(self, bookmark: Bookmark) -> None:
        await self.db.delete(bookmark)
        await self.db.commit()

    async def get_user_bookmarks(
        self,
        user_id: uuid.UUID,
        page: int,
        page_size: int
    ) -> tuple[list[Gist], int]:
        base = (
            select(Gist)
            .join(Bookmark, Bookmark.gist_id == Gist.id)
            .where(
                Bookmark.user_id == user_id,
                Gist.is_deleted == False
            )
            .options(selectinload(Gist.user))
            .order_by(Bookmark.created_at.desc())
        )

        count_result = await self.db.execute(
            select(func.count()).select_from(base.subquery())
        )
        total = count_result.scalar_one()

        offset = (page - 1) * page_size
        result = await self.db.execute(base.offset(offset).limit(page_size))
        return list(result.scalars().all()), total