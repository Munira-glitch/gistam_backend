from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.hashtag import Hashtag, TrendingTopic
from app.models.user import User


class ExploreRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_trending_hashtags(self, limit: int = 10) -> list[Hashtag]:
        result = await self.db.execute(
            select(Hashtag)
            .order_by(Hashtag.trend_score.desc(), Hashtag.gist_count.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_trending_topics(self, region: str | None = None, limit: int = 10) -> list[TrendingTopic]:
        query = select(TrendingTopic).order_by(TrendingTopic.rank.asc()).limit(limit)
        if region:
            query = query.where(TrendingTopic.region == region)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def search_people(
        self,
        query: str,
        page: int,
        page_size: int
    ) -> tuple[list[User], int]:
        search = f"%{query.lower()}%"
        base = (
            select(User)
            .where(
                User.is_active == True,
                User.deleted_at == None,
                (User.username.ilike(search)) | (User.display_name.ilike(search))
            )
            .order_by(User.is_verified.desc())
        )

        count_result = await self.db.execute(
            select(func.count()).select_from(base.subquery())
        )
        total = count_result.scalar_one()

        offset = (page - 1) * page_size
        result = await self.db.execute(base.offset(offset).limit(page_size))
        return list(result.scalars().all()), total

    async def search_by_location(
        self,
        location: str,
        page: int,
        page_size: int
    ) -> tuple[list[User], int]:
        search = f"%{location.lower()}%"
        base = (
            select(User)
            .where(
                User.is_active == True,
                User.deleted_at == None,
                User.show_location == True,
                User.location.ilike(search)
            )
        )

        count_result = await self.db.execute(
            select(func.count()).select_from(base.subquery())
        )
        total = count_result.scalar_one()

        offset = (page - 1) * page_size
        result = await self.db.execute(base.offset(offset).limit(page_size))
        return list(result.scalars().all()), total