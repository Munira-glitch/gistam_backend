from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.user import User
from app.middleware.auth import get_current_user
from app.schemas.settings import PrivacySettingsUpdate, NotificationSettingsUpdate



async def get_settings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await SettingsService(db).get_settings(current_user)


async def update_privacy(
    data: PrivacySettingsUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await SettingsService(db).update_privacy(current_user, data)


async def update_notifications(
    data: NotificationSettingsUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await SettingsService(db).update_notification_preferences(current_user, data)