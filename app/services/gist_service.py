import uuid
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.gist_repository import GistRepository
from app.schemas.gist import GistCreate, GistUpdate, GistResponse, GistFeedResponse
from app.models.gist import Gist
from app.models.user import User


class GistService:
    def __init__(self, db: AsyncSession):
        self.repo = GistRepository(db)

    def _enrich(self, gist: Gist, is_loved: bool, is_bookmarked: bool) -> GistResponse:
        data = GistResponse.model_validate(gist)
        data.is_loved = is_loved
        data.is_bookmarked = is_bookmarked
        return data

    async def _get_interaction_states(
        self,
        gists: list[Gist],
        user_id: uuid.UUID | None
    ) -> list[GistResponse]:
        results = []
        for gist in gists:
            is_loved = False
            is_bookmarked = False
            if user_id:
                is_loved = await self.repo.get_user_love(user_id, gist.id) is not None
                is_bookmarked = await self.repo.get_user_bookmark(user_id, gist.id) is not None
            results.append(self._enrich(gist, is_loved, is_bookmarked))
        return results

    async def create_gist(self, current_user: User, data: GistCreate) -> GistResponse:
        # validate reply/quote references exist
        if data.parent_gist_id:
            parent = await self.repo.get_by_id(data.parent_gist_id)
            if not parent:
                raise HTTPException(status_code=404, detail="Parent gist not found")

        if data.quoted_gist_id:
            quoted = await self.repo.get_by_id(data.quoted_gist_id)
            if not quoted:
                raise HTTPException(status_code=404, detail="Quoted gist not found")

        gist = Gist(
            id=uuid.uuid4(),
            user_id=current_user.id,
            content=data.content,
            gist_type=data.gist_type,
            visibility=data.visibility,
            parent_gist_id=data.parent_gist_id,
            quoted_gist_id=data.quoted_gist_id,
        )
        gist = await self.repo.create(gist)
        return self._enrich(gist, False, False)

    async def get_gist(self, gist_id: uuid.UUID, current_user: User | None) -> GistResponse:
        gist = await self.repo.get_by_id(gist_id)
        if not gist:
            raise HTTPException(status_code=404, detail="Gist not found")

        await self.repo.increment_view(gist_id)

        user_id = current_user.id if current_user else None
        is_loved = await self.repo.get_user_love(user_id, gist_id) is not None if user_id else False
        is_bookmarked = await self.repo.get_user_bookmark(user_id, gist_id) is not None if user_id else False

        return self._enrich(gist, is_loved, is_bookmarked)

    async def get_feed(
        self,
        current_user: User,
        page: int = 1,
        page_size: int = 20
    ) -> GistFeedResponse:
        gists, total = await self.repo.get_feed(current_user.id, page, page_size)
        enriched = await self._get_interaction_states(gists, current_user.id)
        return GistFeedResponse(
            gists=enriched,
            total=total,
            page=page,
            page_size=page_size,
            has_next=(page * page_size) < total
        )

    async def get_user_gists(
        self,
        username: str,
        current_user: User | None,
        page: int = 1,
        page_size: int = 20
    ) -> GistFeedResponse:
        from app.repositories.user_repository import UserRepository
        from app.database import AsyncSession
        user_repo = UserRepository(self.repo.db)
        user = await user_repo.get_by_username(username)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        gists, total = await self.repo.get_user_gists(user.id, page, page_size)
        user_id = current_user.id if current_user else None
        enriched = await self._get_interaction_states(gists, user_id)

        return GistFeedResponse(
            gists=enriched,
            total=total,
            page=page,
            page_size=page_size,
            has_next=(page * page_size) < total
        )

    async def update_gist(
        self,
        gist_id: uuid.UUID,
        current_user: User,
        data: GistUpdate
    ) -> GistResponse:
        gist = await self.repo.get_by_id(gist_id)
        if not gist:
            raise HTTPException(status_code=404, detail="Gist not found")
        if gist.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not your gist")

        gist = await self.repo.update(gist_id, {"content": data.content})
        return self._enrich(gist, False, False)

    async def delete_gist(self, gist_id: uuid.UUID, current_user: User) -> dict:
        gist = await self.repo.get_by_id(gist_id)
        if not gist:
            raise HTTPException(status_code=404, detail="Gist not found")
        if gist.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not your gist")

        await self.repo.soft_delete(gist_id)
        return {"message": "Gist deleted successfully"}