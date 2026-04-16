import uuid
from datetime import datetime
from sqlalchemy import UUID, VARCHAR, INTEGER, TIMESTAMP, ForeignKey, Table, Column, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

# Junction table for gist <-> hashtag (many-to-many)
gist_hashtags = Table(
    "gist_hashtags",
    Base.metadata,
    Column("gist_id", UUID(as_uuid=True), ForeignKey("gists.id"), primary_key=True),
    Column("hashtag_id", UUID(as_uuid=True), ForeignKey("hashtags.id"), primary_key=True),
)


class Hashtag(Base):
    __tablename__ = "hashtags"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tag: Mapped[str] = mapped_column(VARCHAR, unique=True, nullable=False)
    gist_count: Mapped[int] = mapped_column(INTEGER, default=0)
    trend_score: Mapped[int] = mapped_column(INTEGER, default=0)
    last_used_at: Mapped[datetime | None] = mapped_column(TIMESTAMP, nullable=True)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, default=datetime.utcnow)

    gists: Mapped[list["Gist"]] = relationship("Gist", secondary=gist_hashtags, back_populates="hashtags")


class TrendingTopic(Base):
    __tablename__ = "trending_topics"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    hashtag_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("hashtags.id"), nullable=False)
    rank: Mapped[int] = mapped_column(INTEGER, nullable=False)
    gist_count_window: Mapped[int] = mapped_column(INTEGER, default=0)
    region: Mapped[str | None] = mapped_column(VARCHAR, nullable=True)
    window_start: Mapped[datetime | None] = mapped_column(TIMESTAMP, nullable=True)
    window_end: Mapped[datetime | None] = mapped_column(TIMESTAMP, nullable=True)
    calculated_at: Mapped[datetime] = mapped_column(TIMESTAMP, default=datetime.utcnow)