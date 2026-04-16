
import uuid
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.bookmark_repository import BookmarkRepository
from app.repositories.gist_repository import GistRepository
from app.models.bookmark import Bookmark
from app.models.user import User
from app.schemas.gist import GistFeedResponse, GistResponse
from app.schemas.love import LoveStatusResponse


class BookmarkService:
    def __init__(self, db: AsyncSession):
        self.repo = BookmarkRepository(db)
        self.gist_repo = GistRepository(db)

    async def bookmark(self, current_user: User, gist_id: uuid.UUID) -> dict:
        gist = await self.gist_repo.get_by_id(gist_id)
        if not gist:
            raise HTTPException(status_code=404, detail="Gist not found")

        existing = await self.repo.get(current_user.id, gist_id)
        if existing:
            raise HTTPException(status_code=409, detail="Already bookmarked")

        bookmark = Bookmark(
            id=uuid.uuid4(),
            user_id=current_user.id,
            gist_id=gist_id
        )
        await self.repo.create(bookmark)
        return {"message": "Gist bookmarked", "is_bookmarked": True}

    async def unbookmark(self, current_user: User, gist_id: uuid.UUID) -> dict:
        bookmark = await self.repo.get(current_user.id, gist_id)
        if not bookmark:
            raise HTTPException(status_code=404, detail="Bookmark not found")

        await self.repo.delete(bookmark)
        return {"message": "Bookmark removed", "is_bookmarked": False}

    async def get_bookmarks(
        self,
        current_user: User,
        page: int,
        page_size: int
    ) -> GistFeedResponse:
        gists, total = await self.repo.get_user_bookmarks(
            current_user.id, page, page_size
        )

        enriched = []
        for gist in gists:
            love = await self.gist_repo.get_user_love(current_user.id, gist.id)
            enriched.append(GistResponse.model_validate(gist, update={
                "is_loved": love is not None,
                "is_bookmarked": True  # they're all bookmarked by definition
            }))

        return GistFeedResponse(
            gists=enriched,
            total=total,
            page=page,
            page_size=page_size,
            has_next=(page * page_size) < total
        )