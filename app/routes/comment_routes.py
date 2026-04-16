
from fastapi import APIRouter
from app.controllers.comment_controller import (
    create_comment, get_comments, delete_comment
)

router = APIRouter(prefix="/gists", tags=["Comments"])

router.post("/{gist_id}/comments")(create_comment)
router.get("/{gist_id}/comments")(get_comments)
router.delete("/{gist_id}/comments/{comment_id}")(delete_comment)