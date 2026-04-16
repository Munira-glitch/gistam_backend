import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.notification_repository import NotificationRepository
from app.models.notification import Notification
from app.models.user import User
from app.models.enums import NotificationType
from app.schemas.notification import (
    NotificationListResponse, NotificationResponse
)
from fastapi import HTTPException


class NotificationService:
    def __init__(self, db: AsyncSession):
        self.repo = NotificationRepository(db)

    
    async def create_notification(
        self,
        recipient_id: uuid.UUID,
        actor_id: uuid.UUID,
        notification_type: NotificationType,
        gist_id: uuid.UUID | None = None,
        payload: dict | None = None
    ) -> Notification | None:
        if recipient_id == actor_id:
            return None

        # check user's notification preferences
        allowed = await self._is_notification_allowed(recipient_id, notification_type)
        if not allowed:
            return None

        exists = await self.repo.already_exists(
            recipient_id, actor_id, notification_type, gist_id
        )
        if exists:
            return None

        notification = Notification(
            id=uuid.uuid4(),
            recipient_id=recipient_id,
            actor_id=actor_id,
            gist_id=gist_id,
            notification_type=notification_type,
            is_read=False,
            payload=payload or {}
        )
        return await self.repo.create(notification)

    async def get_notifications(
        self,
        current_user: User,
        page: int,
        page_size: int,
        unread_only: bool = False
    ) -> NotificationListResponse:
        notifications, total = await self.repo.get_user_notifications(
            current_user.id, page, page_size, unread_only
        )
        unread_count = await self.repo.get_unread_count(current_user.id)

        return NotificationListResponse(
            notifications=[NotificationResponse.model_validate(n) for n in notifications],
            total=total,
            unread_count=unread_count,
            page=page,
            page_size=page_size,
            has_next=(page * page_size) < total
        )

    async def mark_as_read(self, current_user: User, notification_id: uuid.UUID) -> dict:
        notification = await self.repo.get_by_id(notification_id)
        if not notification:
            raise HTTPException(status_code=404, detail="Notification not found")
        if notification.recipient_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not your notification")

        await self.repo.mark_as_read(notification_id, current_user.id)
        return {"message": "Marked as read"}

    async def mark_all_as_read(self, current_user: User) -> dict:
        await self.repo.mark_all_as_read(current_user.id)
        return {"message": "All notifications marked as read"}

    # app/services/notification_service.py — add this helper method to NotificationService

async def _is_notification_allowed(
    self,
    recipient_id: uuid.UUID,
    notification_type: NotificationType
) -> bool:
    from app.repositories.user_repository import UserRepository
    from sqlalchemy.ext.asyncio import AsyncSession

    user_repo = UserRepository(self.repo.db)
    user = await user_repo.get_by_id(recipient_id)
    if not user:
        return False

    prefs = user.notification_preferences or {}

    # map notification types to preference keys
    type_to_pref = {
        NotificationType.love: "likes",
        NotificationType.comment: "comments",
        NotificationType.repost: "reposts",
        NotificationType.follow: "new_followers",
        NotificationType.mention: "mentions",
    }

    pref_key = type_to_pref.get(notification_type)
    if not pref_key:
        return True  # unknown type — allow by default

    return prefs.get(pref_key, True)