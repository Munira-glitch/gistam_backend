from fastapi import APIRouter
from app.controllers.love_controller import love_gist, unlove_gist

router = APIRouter(prefix="/gists", tags=["Loves"])

router.post("/{gist_id}/love")(love_gist)
router.delete("/{gist_id}/love")(unlove_gist)