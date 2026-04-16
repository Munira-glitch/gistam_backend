import uuid
from datetime import datetime
from sqlalchemy import UUID, TIMESTAMP, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Bookmark(Base):
    __tablename__ = "bookmarks"
    __table_args__ = (UniqueConstraint("user_id", "gist_id"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    gist_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("gists.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, default=datetime.utcnow)

    user: Mapped["User"] = relationship("User", back_populates="bookmarks")
    gist: Mapped["Gist"] = relationship("Gist", back_populates="bookmarks")