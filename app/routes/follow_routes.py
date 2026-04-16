
from fastapi import APIRouter
from app.controllers.follow_controller import (
    follow_user, unfollow_user,
    get_followers, get_following
)

router = APIRouter(prefix="/users", tags=["Follows"])

router.post("/{username}/follow")(follow_user)
router.delete("/{username}/follow")(unfollow_user)
router.get("/{username}/followers")(get_followers)
router.get("/{username}/following")(get_following)