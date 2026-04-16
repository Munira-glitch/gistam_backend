import uuid
from datetime import datetime
from app.schemas.base import AppSchema


class LoveResponse(AppSchema):
    id: uuid.UUID
    user_id: uuid.UUID
    gist_id: uuid.UUID
    created_at: datetime


class LoveStatusResponse(AppSchema):
    gist_id: uuid.UUID
    is_loved: bool
    love_count: int