
import uuid
from app.tasks.notification_tasks import notify_love
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.love_repository import LoveRepository
from app.repositories.gist_repository import GistRepository
from app.models.love import Love
from app.models.user import User
from app.schemas.love import LoveStatusResponse


class LoveService:
    def __init__(self, db: AsyncSession):
        self.repo = LoveRepository(db)
        self.gist_repo = GistRepository(db)

    async def love(self, current_user: User, gist_id: uuid.UUID) -> LoveStatusResponse:
        gist = await self.gist_repo.get_by_id(gist_id)
        if not gist:
            raise HTTPException(status_code=404, detail="Gist not found")

        existing = await self.repo.get(current_user.id, gist_id)
        if existing:
            raise HTTPException(status_code=409, detail="Already loved this gist")

        love = Love(id=uuid.uuid4(), user_id=current_user.id, gist_id=gist_id)
        await self.repo.create(love)

        notify_love.delay(
    recipient_id=str(gist.user_id),
    actor_id=str(current_user.id),
    gist_id=str(gist_id),
    payload={
        "actor_username": current_user.username,
        "actor_display_name": current_user.display_name,
        "gist_preview": gist.content[:100] if gist.content else ""
    }
)

        return LoveStatusResponse(
            gist_id=gist_id,
            is_loved=True,
            love_count=gist.love_count + 1
        )

    async def unlove(self, current_user: User, gist_id: uuid.UUID) -> LoveStatusResponse:
        gist = await self.gist_repo.get_by_id(gist_id)
        if not gist:
            raise HTTPException(status_code=404, detail="Gist not found")

        love = await self.repo.get(current_user.id, gist_id)
        if not love:
            raise HTTPException(status_code=404, detail="You have not loved this gist")

        await self.repo.delete(love)

        return LoveStatusResponse(
            gist_id=gist_id,
            is_loved=False,
            love_count=max(0, gist.love_count - 1)
        )