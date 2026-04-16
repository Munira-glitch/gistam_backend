from fastapi import APIRouter
from app.controllers.notification_controller import (
    get_notifications, mark_as_read, mark_all_as_read
)

router = APIRouter(prefix="/notifications", tags=["Notifications"])

router.get("/")(get_notifications)
router.patch("/{notification_id}/read")(mark_as_read)
router.patch("/read-all")(mark_all_as_read)