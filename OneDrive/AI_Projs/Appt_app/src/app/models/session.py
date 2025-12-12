from __future__ import annotations

from typing import Any

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin, UUIDPrimaryKeyMixin, GUID


class ConversationSession(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "conversation_session"
    __table_args__ = (
        UniqueConstraint("session_token", name="uq_session_token"),
        Index("idx_session_practice", "practice_id"),
        Index("idx_session_outcome", "outcome"),
    )

    practice_id: Mapped[Any] = mapped_column(GUID(), ForeignKey("practice.id"), nullable=False)
    practice = relationship("Practice", back_populates="conversation_sessions")

    session_token: Mapped[str | None] = mapped_column(String(255))
    channel: Mapped[str] = mapped_column(String(20), nullable=False)

    current_state: Mapped[str | None] = mapped_column(String(100))
    state_history: Mapped[list[Any]] = mapped_column(default=list)
    collected_data: Mapped[dict[str, Any]] = mapped_column(default=dict)

    contact_phone: Mapped[str | None] = mapped_column(String(20))
    contact_email: Mapped[str | None] = mapped_column(String(255))

    otp_code: Mapped[str | None] = mapped_column(String(10))
    otp_sent_at: Mapped[Any | None] = mapped_column(DateTime(timezone=True))
    otp_attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    otp_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    outcome: Mapped[str | None] = mapped_column(String(50))
    lead_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("lead.id"))
    lead = relationship("Lead", back_populates="conversation_sessions")
    appointment_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("appointment.id"))
    appointment = relationship("Appointment")

    started_at: Mapped[Any | None] = mapped_column(DateTime(timezone=True))
    last_activity_at: Mapped[Any | None] = mapped_column(DateTime(timezone=True))
    ended_at: Mapped[Any | None] = mapped_column(DateTime(timezone=True))

    metadata_: Mapped[dict[str, Any]] = mapped_column("metadata", default=dict)

    call_sid: Mapped[str | None] = mapped_column(String(100))
    caller_number: Mapped[str | None] = mapped_column(String(20))

    def __repr__(self) -> str:
        return f"ConversationSession(id={self.id}, channel={self.channel}, outcome={self.outcome})"
