from fastapi import APIRouter
from app.controllers.explore_controller import (
    get_trending, search_people, search_by_location
)

router = APIRouter(prefix="/explore", tags=["Explore"])

router.get("/trending")(get_trending)
router.get("/people")(search_people)
router.get("/location")(search_by_location)