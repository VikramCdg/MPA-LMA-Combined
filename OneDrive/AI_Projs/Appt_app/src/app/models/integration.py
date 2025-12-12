from __future__ import annotations

from typing import Any

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin, UUIDPrimaryKeyMixin, GUID


class CalendarIntegration(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "calendar_integration"

    practice_id: Mapped[Any] = mapped_column(GUID(), ForeignKey("practice.id"), nullable=False)
    practice = relationship("Practice", back_populates="calendar_integrations")

    provider_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("provider.id"))
    provider = relationship("Provider", back_populates="calendar_integrations")

    calendar_type: Mapped[str] = mapped_column(String(50), nullable=False)

    access_token: Mapped[str | None] = mapped_column(Text)
    refresh_token: Mapped[str | None] = mapped_column(Text)
    token_expires_at: Mapped[Any | None] = mapped_column(DateTime(timezone=True))

    calendar_id: Mapped[str | None] = mapped_column(String(255))
    calendar_name: Mapped[str | None] = mapped_column(String(255))

    sync_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    sync_direction: Mapped[str | None] = mapped_column(String(20), default="bidirectional")
    last_sync_at: Mapped[Any | None] = mapped_column(DateTime(timezone=True))
    sync_status: Mapped[str | None] = mapped_column(String(50))

    metadata_: Mapped[dict[str, Any]] = mapped_column("metadata", default=dict)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    __table_args__ = (Index("idx_calendar_integration_practice", "practice_id"),)

    def __repr__(self) -> str:
        return f"CalendarIntegration(id={self.id}, type={self.calendar_type})"
