from __future__ import annotations

from typing import Any

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin, UUIDPrimaryKeyMixin, GUID


class Staff(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "staff"
    __table_args__ = (
        Index("idx_staff_practice", "practice_id"),
        UniqueConstraint("email", name="uq_staff_email"),
    )

    practice_id: Mapped[Any] = mapped_column(GUID(), ForeignKey("practice.id"), nullable=False)
    practice = relationship("Practice", back_populates="staff")

    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(20))

    password_hash: Mapped[str | None] = mapped_column(String(255))
    role: Mapped[str | None] = mapped_column(String(50), default="receptionist")
    permissions: Mapped[dict[str, Any]] = mapped_column(default=dict)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    last_login: Mapped[Any | None] = mapped_column(DateTime(timezone=True))

    metadata_: Mapped[dict[str, Any] | None] = mapped_column("metadata", default=dict)

    def __repr__(self) -> str:
        return f"Staff(id={self.id}, email={self.email!r}, role={self.role})"
