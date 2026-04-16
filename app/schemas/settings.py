from app.schemas.base import AppSchema
from typing import Optional


class PrivacySettingsUpdate(AppSchema):
    is_private: Optional[bool] = None
    show_location: Optional[bool] = None
    show_activity_status: Optional[bool] = None
    show_date_of_birth: Optional[bool] = None


class NotificationSettingsUpdate(AppSchema):
    likes: Optional[bool] = None
    comments: Optional[bool] = None
    reposts: Optional[bool] = None
    new_followers: Optional[bool] = None
    mentions: Optional[bool] = None