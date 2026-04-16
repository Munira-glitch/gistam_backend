
import uuid
from app.tasks.notification_tasks import notify_comment
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.gist_repository import GistRepository
from app.models.gist import Gist
from app.models.user import User
from app.models.enums import GistType, Visibility
from app.schemas.gist import CommentCreate, GistResponse, GistFeedResponse


class CommentService:
    def __init__(self, db: AsyncSession):
        self.repo = GistRepository(db)

    async def create_comment(
        self,
        current_user: User,
        data: CommentCreate
    ) -> GistResponse:
        parent = await self.repo.get_by_id(data.parent_gist_id)
        if not parent:
            raise HTTPException(status_code=404, detail="Gist not found")

        comment = Gist(
            id=uuid.uuid4(),
            user_id=current_user.id,
            content=data.content,
            gist_type=GistType.reply,
            parent_gist_id=data.parent_gist_id,
            visibility=Visibility.public,
        )
        comment = await self.repo.create(comment)

        # bump comment count on the parent
        await self.repo.increment_comment_count(data.parent_gist_id)

        notify_comment.delay(
    recipient_id=str(parent.user_id),
    actor_id=str(current_user.id),
    gist_id=str(data.parent_gist_id),
    payload={
        "actor_username": current_user.username,
        "actor_display_name": current_user.display_name,
        "comment_preview": data.content[:100]
    }
)

        return GistResponse.model_validate(comment, update={
            "is_loved": False,
            "is_bookmarked": False
        })

    async def get_comments(
        self,
        gist_id: uuid.UUID,
        current_user: User | None,
        page: int,
        page_size: int
    ) -> GistFeedResponse:
        parent = await self.repo.get_by_id(gist_id)
        if not parent:
            raise HTTPException(status_code=404, detail="Gist not found")

        comments, total = await self.repo.get_comments(gist_id, page, page_size)
        user_id = current_user.id if current_user else None

        enriched = []
        for comment in comments:
            is_loved = await self.repo.get_user_love(user_id, comment.id) is not None if user_id else False
            is_bookmarked = await self.repo.get_user_bookmark(user_id, comment.id) is not None if user_id else False
            enriched.append(GistResponse.model_validate(comment, update={
                "is_loved": is_loved,
                "is_bookmarked": is_bookmarked
            }))

        return GistFeedResponse(
            gists=enriched,
            total=total,
            page=page,
            page_size=page_size,
            has_next=(page * page_size) < total
        )

    async def delete_comment(
        self,
        comment_id: uuid.UUID,
        current_user: User
    ) -> dict:
        comment = await self.repo.get_by_id(comment_id)
        if not comment:
            raise HTTPException(status_code=404, detail="Comment not found")
        if comment.gist_type != GistType.reply:
            raise HTTPException(status_code=400, detail="This is not a comment")
        if comment.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not your comment")

        await self.repo.soft_delete(comment_id)
        await self.repo.decrement_comment_count(comment.parent_gist_id)

        return {"message": "Comment deleted successfully"}