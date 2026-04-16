import uuid
from datetime import datetime
from app.schemas.base import AppSchema
from app.schemas.user import UserPublicResponse


class FollowResponse(AppSchema):
    id: uuid.UUID
    follower_id: uuid.UUID
    following_id: uuid.UUID
    is_accepted: bool
    created_at: datetime


class FollowersListResponse(AppSchema):
    users: list[UserPublicResponse]
    total: int


class FollowingListResponse(AppSchema):
    users: list[UserPublicResponse]
    total: int