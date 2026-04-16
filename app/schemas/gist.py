import uuid
from datetime import datetime
from typing import Optional
from app.schemas.base import AppSchema
from app.schemas.user import UserPublicResponse
from app.models.enums import GistType, Visibility


class GistCreate(AppSchema):
    content: str
    gist_type: GistType = GistType.original
    visibility: Visibility = Visibility.public
    parent_gist_id: Optional[uuid.UUID] = None
    quoted_gist_id: Optional[uuid.UUID] = None


class GistUpdate(AppSchema):
    content: str

class CommentCreate(AppSchema):
    content: str
    parent_gist_id: uuid.UUID 




class GistResponse(AppSchema):
    id: uuid.UUID
    user_id: uuid.UUID
    content: Optional[str]
    gist_type: GistType
    visibility: Visibility
    love_count: int
    comment_count: int
    repost_count: int
    view_count: int
    is_pinned: bool
    is_edited: bool
    parent_gist_id: Optional[uuid.UUID]
    quoted_gist_id: Optional[uuid.UUID]
    created_at: datetime
    updated_at: datetime
    user: UserPublicResponse
    # ← new fields for authenticated feed
    is_loved: bool = False
    is_bookmarked: bool = False


class GistFeedResponse(AppSchema):
    gists: list[GistResponse]
    total: int
    page: int
    page_size: int
    has_next: bool