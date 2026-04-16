from pydantic import BaseModel
from app.schemas.base import AppSchema
from app.schemas.user import UserPublicResponse
import uuid
from datetime import datetime


class HashtagResponse(AppSchema):
    id: uuid.UUID
    tag: str
    gist_count: int
    trend_score: int
    last_used_at: datetime | None


class TrendingTopicResponse(AppSchema):
    id: uuid.UUID
    hashtag_id: uuid.UUID
    rank: int
    gist_count_window: int
    region: str | None
    calculated_at: datetime


class TrendingResponse(AppSchema):
    hashtags: list[HashtagResponse]


class PeopleSearchResponse(AppSchema):
    users: list[UserPublicResponse]
    total: int
    page: int
    page_size: int
    has_next: bool


class LocationSearchResponse(AppSchema):
    users: list[UserPublicResponse]
    total: int
    page: int
    page_size: int
    has_next: bool