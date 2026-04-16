import uuid
from datetime import datetime
from sqlalchemy import UUID, TEXT, VARCHAR, BOOLEAN, INTEGER, TIMESTAMP, ForeignKey, Enum
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.enums import GistType, Visibility


class Gist(Base):
    __tablename__ = "gists"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    parent_gist_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("gists.id"), nullable=True)
    quoted_gist_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("gists.id"), nullable=True)
    content: Mapped[str | None] = mapped_column(TEXT, nullable=True)
    gist_type: Mapped[GistType] = mapped_column(Enum(GistType), default=GistType.original)
    love_count: Mapped[int] = mapped_column(INTEGER, default=0)
    comment_count: Mapped[int] = mapped_column(INTEGER, default=0)
    repost_count: Mapped[int] = mapped_column(INTEGER, default=0)
    view_count: Mapped[int] = mapped_column(INTEGER, default=0)
    is_pinned: Mapped[bool] = mapped_column(BOOLEAN, default=False)
    is_edited: Mapped[bool] = mapped_column(BOOLEAN, default=False)
    is_deleted: Mapped[bool] = mapped_column(BOOLEAN, default=False)
    visibility: Mapped[Visibility] = mapped_column(Enum(Visibility), default=Visibility.public)
    metadata_: Mapped[dict | None] = mapped_column("metadata", JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at: Mapped[datetime | None] = mapped_column(TIMESTAMP, nullable=True)
    bookmarks: Mapped[list["Bookmark"]] = relationship("Bookmark", back_populates="gist")

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="gists", foreign_keys=[user_id])
    loves: Mapped[list["Love"]] = relationship("Love", back_populates="gist")
    media: Mapped[list["Media"]] = relationship("Media", back_populates="gist")
    parent: Mapped["Gist | None"] = relationship("Gist", remote_side="Gist.id", foreign_keys=[parent_gist_id])
    quoted: Mapped["Gist | None"] = relationship("Gist", remote_side="Gist.id", foreign_keys=[quoted_gist_id])
    hashtags: Mapped[list["Hashtag"]] = relationship("Hashtag", secondary="gist_hashtags", back_populates="gists")