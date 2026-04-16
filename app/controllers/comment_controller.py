
import uuid
from fastapi import Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.user import User
from app.middleware.auth import get_current_user, get_current_user_optional
from app.schemas.gist import CommentCreate
from app.services.comment_service import CommentService


async def create_comment(
    gist_id: uuid.UUID,
    data: CommentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    data.parent_gist_id = gist_id
    return await CommentService(db).create_comment(current_user, data)


async def get_comments(
    gist_id: uuid.UUID,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    return await CommentService(db).get_comments(gist_id, current_user, page, page_size)


async def delete_comment(
    gist_id: uuid.UUID,
    comment_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await CommentService(db).delete_comment(comment_id, current_user)