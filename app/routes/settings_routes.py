from fastapi import APIRouter
from app.controllers.settings_controller import (
    get_settings, update_privacy, update_notifications
)

router = APIRouter(prefix="/settings", tags=["Settings"])

router.get("/")(get_settings)
router.patch("/privacy")(update_privacy)
router.patch("/notifications")(update_notifications)