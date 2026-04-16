
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.models.love import Love
from app.models.gist import Gist


class LoveRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, user_id: uuid.UUID, gist_id: uuid.UUID) -> Love | None:
        result = await self.db.execute(
            select(Love).where(Love.user_id == user_id, Love.gist_id == gist_id)
        )
        return result.scalar_one_or_none()

    async def create(self, love: Love) -> Love:
        self.db.add(love)
        await self.db.execute(
            update(Gist).where(Gist.id == love.gist_id)
            .values(love_count=Gist.love_count + 1)
        )
        await self.db.commit()
        return love

    async def delete(self, love: Love) -> None:
        await self.db.delete(love)
        await self.db.execute(
            update(Gist).where(Gist.id == love.gist_id)
            .values(love_count=Gist.love_count - 1)
        )
        await self.db.commit()