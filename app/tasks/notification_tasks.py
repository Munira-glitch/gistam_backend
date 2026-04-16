import uuid
import asyncio
from app.celery_app import celery_app
from app.models.enums import NotificationType


def run_async(coro):
    """Helper to run async code inside a sync Celery task."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


async def _create_notification(
    recipient_id: str,
    actor_id: str,
    notification_type: str,
    gist_id: str | None = None,
    payload: dict | None = None
):
    from app.database import SessionLocal
    from app.services.notification_service import NotificationService
    from app.models.enums import NotificationType

    async with SessionLocal() as db:
        service = NotificationService(db)
        await service.create_notification(
            recipient_id=uuid.UUID(recipient_id),
            actor_id=uuid.UUID(actor_id),
            notification_type=NotificationType(notification_type),
            gist_id=uuid.UUID(gist_id) if gist_id else None,
            payload=payload
        )


@celery_app.task(name="notify_love", bind=True, max_retries=3)
def notify_love(self, recipient_id: str, actor_id: str, gist_id: str, payload: dict):
    """Fired when someone loves a gist."""
    try:
        run_async(_create_notification(
            recipient_id=recipient_id,
            actor_id=actor_id,
            notification_type=NotificationType.love,
            gist_id=gist_id,
            payload=payload
        ))
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)


@celery_app.task(name="notify_comment", bind=True, max_retries=3)
def notify_comment(self, recipient_id: str, actor_id: str, gist_id: str, payload: dict):
    """Fired when someone comments on a gist."""
    try:
        run_async(_create_notification(
            recipient_id=recipient_id,
            actor_id=actor_id,
            notification_type=NotificationType.comment,
            gist_id=gist_id,
            payload=payload
        ))
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)


@celery_app.task(name="notify_follow", bind=True, max_retries=3)
def notify_follow(self, recipient_id: str, actor_id: str, payload: dict):
    """Fired when someone follows a user."""
    try:
        run_async(_create_notification(
            recipient_id=recipient_id,
            actor_id=actor_id,
            notification_type=NotificationType.follow,
            payload=payload
        ))
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)


@celery_app.task(name="notify_repost", bind=True, max_retries=3)
def notify_repost(self, recipient_id: str, actor_id: str, gist_id: str, payload: dict):
    """Fired when someone reposts a gist."""
    try:
        run_async(_create_notification(
            recipient_id=recipient_id,
            actor_id=actor_id,
            notification_type=NotificationType.repost,
            gist_id=gist_id,
            payload=payload
        ))
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)


@celery_app.task(name="notify_mention", bind=True, max_retries=3)
def notify_mention(self, recipient_id: str, actor_id: str, gist_id: str, payload: dict):
    """Fired when someone is mentioned in a gist."""
    try:
        run_async(_create_notification(
            recipient_id=recipient_id,
            actor_id=actor_id,
            notification_type=NotificationType.mention,
            gist_id=gist_id,
            payload=payload
        ))
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)