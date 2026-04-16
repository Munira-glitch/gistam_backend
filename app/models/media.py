import uuid
from datetime import datetime
from sqlalchemy import UUID, VARCHAR, INTEGER, TIMESTAMP, ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.enums import MediaType


class Media(Base):
    __tablename__ = "media"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    gist_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("gists.id"), nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    media_type: Mapped[MediaType] = mapped_column(Enum(MediaType), nullable=False)
    url: Mapped[str] = mapped_column(VARCHAR, nullable=False)
    thumbnail_url: Mapped[str | None] = mapped_column(VARCHAR, nullable=True)
    width: Mapped[int | None] = mapped_column(INTEGER, nullable=True)
    height: Mapped[int | None] = mapped_column(INTEGER, nullable=True)
    file_size: Mapped[int | None] = mapped_column(INTEGER, nullable=True)
    display_order: Mapped[int] = mapped_column(INTEGER, default=0)
    alt_text: Mapped[str | None] = mapped_column(VARCHAR, nullable=True)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, default=datetime.utcnow)

    gist: Mapped["Gist"] = relationship("Gist", back_populates="media")