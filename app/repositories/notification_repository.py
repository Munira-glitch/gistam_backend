import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func
from app.models.notification import Notification
from app.models.enums import NotificationType


class NotificationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, notification: Notification) -> Notification:
        self.db.add(notification)
        await self.db.commit()
        await self.db.refresh(notification)
        return notification

    async def get_by_id(self, notification_id: uuid.UUID) -> Notification | None:
        result = await self.db.execute(
            select(Notification).where(Notification.id == notification_id)
        )
        return result.scalar_one_or_none()

    async def get_user_notifications(
        self,
        user_id: uuid.UUID,
        page: int,
        page_size: int,
        unread_only: bool = False
    ) -> tuple[list[Notification], int]:
        base = (
            select(Notification)
            .where(Notification.recipient_id == user_id)
            .order_by(Notification.created_at.desc())
        )

        if unread_only:
            base = base.where(Notification.is_read == False)

        count_result = await self.db.execute(
            select(func.count()).select_from(base.subquery())
        )
        total = count_result.scalar_one()

        offset = (page - 1) * page_size
        result = await self.db.execute(base.offset(offset).limit(page_size))
        return list(result.scalars().all()), total

    async def get_unread_count(self, user_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count()).where(
                Notification.recipient_id == user_id,
                Notification.is_read == False
            )
        )
        return result.scalar_one()

    async def mark_as_read(self, notification_id: uuid.UUID, user_id: uuid.UUID) -> None:
        from datetime import datetime
        await self.db.execute(
            update(Notification)
            .where(
                Notification.id == notification_id,
                Notification.recipient_id == user_id
            )
            .values(is_read=True, read_at=datetime.utcnow())
        )
        await self.db.commit()

    async def mark_all_as_read(self, user_id: uuid.UUID) -> None:
        from datetime import datetime
        await self.db.execute(
            update(Notification)
            .where(
                Notification.recipient_id == user_id,
                Notification.is_read == False
            )
            .values(is_read=True, read_at=datetime.utcnow())
        )
        await self.db.commit()

    async def already_exists(
        self,
        recipient_id: uuid.UUID,
        actor_id: uuid.UUID,
        notification_type: NotificationType,
        gist_id: uuid.UUID | None = None
    ) -> bool:
        query = select(Notification).where(
            Notification.recipient_id == recipient_id,
            Notification.actor_id == actor_id,
            Notification.notification_type == notification_type,
        )
        if gist_id:
            query = query.where(Notification.gist_id == gist_id)

        result = await self.db.execute(query)
        return result.scalar_one_or_none() is not None