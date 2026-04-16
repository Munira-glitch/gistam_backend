
import uuid
from fastapi import Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.user import User
from app.middleware.auth import get_current_user, get_current_user_optional
from app.schemas.gist import GistCreate, GistUpdate
from app.services.gist_service import GistService
from fastapi import Request
from app.middleware.rate_limit import limiter


async def create_gist(
    request: Request,       
    data: GistCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await GistService(db).create_gist(current_user, data)

create_gist = limiter.limit("30/minute")(create_gist)


async def get_gist(
    gist_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    return await GistService(db).get_gist(gist_id, current_user)


async def get_feed(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await GistService(db).get_feed(current_user, page, page_size)


async def get_user_gists(
    username: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    return await GistService(db).get_user_gists(username, current_user, page, page_size)


async def update_gist(
    gist_id: uuid.UUID,
    data: GistUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await GistService(db).update_gist(gist_id, current_user, data)


async def delete_gist(
    gist_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await GistService(db).delete_gist(gist_id, current_user)