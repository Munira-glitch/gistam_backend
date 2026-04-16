
from fastapi import APIRouter
from app.controllers.bookmark_controller import (
    bookmark_gist, unbookmark_gist, get_bookmarks
)

router = APIRouter(tags=["Bookmarks"])

router.post("/gists/{gist_id}/bookmark")(bookmark_gist)
router.delete("/gists/{gist_id}/bookmark")(unbookmark_gist)
router.get("/users/me/bookmarks")(get_bookmarks)