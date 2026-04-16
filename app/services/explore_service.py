
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.explore_repository import ExploreRepository
from app.schemas.explore import (
    TrendingResponse, HashtagResponse,
    PeopleSearchResponse, LocationSearchResponse
)
from app.schemas.user import UserPublicResponse


class ExploreService:
    def __init__(self, db: AsyncSession):
        self.repo = ExploreRepository(db)

    async def get_trending(self, limit: int = 10) -> TrendingResponse:
        hashtags = await self.repo.get_trending_hashtags(limit)
        return TrendingResponse(
            hashtags=[HashtagResponse.model_validate(h) for h in hashtags]
        )

    async def search_people(
        self,
        query: str,
        page: int,
        page_size: int
    ) -> PeopleSearchResponse:
        users, total = await self.repo.search_people(query, page, page_size)
        return PeopleSearchResponse(
            users=[UserPublicResponse.model_validate(u) for u in users],
            total=total,
            page=page,
            page_size=page_size,
            has_next=(page * page_size) < total
        )

    async def search_by_location(
        self,
        location: str,
        page: int,
        page_size: int
    ) -> LocationSearchResponse:
        users, total = await self.repo.search_by_location(location, page, page_size)
        return LocationSearchResponse(
            users=[UserPublicResponse.model_validate(u) for u in users],
            total=total,
            page=page,
            page_size=page_size,
            has_next=(page * page_size) < total
        )