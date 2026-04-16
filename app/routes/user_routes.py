from fastapi import APIRouter
from app.controllers.user_controller import (
    get_profile, update_profile,
    change_password, delete_account
)
from app.controllers.user_controller import who_to_follow

router = APIRouter(prefix="/users", tags=["Users"])

router.get("/{username}")(get_profile)
router.patch("/me")(update_profile)
router.post("/me/change-password")(change_password)
router.delete("/me")(delete_account)

router.get("/suggestions/who-to-follow")(who_to_follow)