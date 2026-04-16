import uuid
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from sqlalchemy import (
    UUID, VARCHAR, TEXT, BOOLEAN, DATE,
    TIMESTAMP, String
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username: Mapped[str] = mapped_column(VARCHAR, unique=True, nullable=False)
    email: Mapped[str] = mapped_column(VARCHAR, unique=True, nullable=False)
    password_hash: Mapped[str | None] = mapped_column(VARCHAR, nullable=True)
    display_name: Mapped[str | None] = mapped_column(VARCHAR, nullable=True)
    bio: Mapped[str | None] = mapped_column(TEXT, nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(VARCHAR, nullable=True)
    header_url: Mapped[str | None] = mapped_column(VARCHAR, nullable=True)
    location: Mapped[str | None] = mapped_column(VARCHAR, nullable=True)
    show_location: Mapped[bool] = mapped_column(BOOLEAN, default=False)
    website_url: Mapped[str | None] = mapped_column(VARCHAR, nullable=True)
    phone_number: Mapped[str | None] = mapped_column(VARCHAR, nullable=True)
    date_of_birth: Mapped[datetime | None] = mapped_column(DATE, nullable=True)
    show_date_of_birth: Mapped[bool] = mapped_column(BOOLEAN, default=False)
    is_verified: Mapped[bool] = mapped_column(BOOLEAN, default=False)
    is_private: Mapped[bool] = mapped_column(BOOLEAN, default=False)
    is_active: Mapped[bool] = mapped_column(BOOLEAN, default=True)
    is_suspended: Mapped[bool] = mapped_column(BOOLEAN, default=False)
    show_activity_status: Mapped[bool] = mapped_column(BOOLEAN, default=True)
    bookmarks: Mapped[list["Bookmark"]] = relationship("Bookmark", back_populates="user")

    notification_preferences: Mapped[dict] = mapped_column(
    JSONB,
    default=lambda: {
        "likes": True,
        "comments": True,
        "reposts": True,
        "new_followers": True,
        "mentions": True,
    },
    nullable=False,
    server_default='{"likes":true,"comments":true,"reposts":true,"new_followers":true,"mentions":true}'
)

    last_seen_at: Mapped[datetime | None] = mapped_column(TIMESTAMP, nullable=True)
    oauth_provider: Mapped[str | None] = mapped_column(VARCHAR, nullable=True)
    oauth_provider_id: Mapped[str | None] = mapped_column(VARCHAR, nullable=True)
    email_verified_at: Mapped[datetime | None] = mapped_column(TIMESTAMP, nullable=True)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at: Mapped[datetime | None] = mapped_column(TIMESTAMP, nullable=True)

    # Relationships
    gists: Mapped[list["Gist"]] = relationship("Gist", back_populates="user", foreign_keys="Gist.user_id")
    loves: Mapped[list["Love"]] = relationship("Love", back_populates="user")
    followers: Mapped[list["Follow"]] = relationship("Follow", back_populates="following", foreign_keys="Follow.following_id")
    following: Mapped[list["Follow"]] = relationship("Follow", back_populates="follower", foreign_keys="Follow.follower_id")