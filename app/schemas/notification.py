import uuid
from datetime import datetime
from typing import Optional, Any
from app.schemas.base import AppSchema
from app.schemas.user import UserPublicResponse
from app.models.enums import NotificationType


class NotificationResponse(AppSchema):
    id: uuid.UUID
    recipient_id: uuid.UUID
    actor_id: uuid.UUID
    gist_id: Optional[uuid.UUID]
    notification_type: NotificationType
    is_read: bool
    payload: Optional[dict[str, Any]]
    read_at: Optional[datetime]
    created_at: datetime


class NotificationListResponse(AppSchema):
    notifications: list[NotificationResponse]
    total: int
    unread_count: int
    page: int
    page_size: int
    has_next: bool


class MarkReadRequest(AppSchema):
    notification_ids: list[uuid.UUID]