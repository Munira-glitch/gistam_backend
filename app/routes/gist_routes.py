
from fastapi import APIRouter
from app.controllers.gist_controller import (
    create_gist, get_gist, get_feed,
    get_user_gists, update_gist, delete_gist
)

router = APIRouter(prefix="/gists", tags=["Gists"])

router.post("/")(create_gist)
router.get("/feed")(get_feed)
router.get("/user/{username}")(get_user_gists)
router.get("/{gist_id}")(get_gist)
router.patch("/{gist_id}")(update_gist)
router.delete("/{gist_id}")(delete_gist)