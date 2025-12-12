from __future__ import annotations

from typing import Any

from sqlalchemy import Boolean, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin, UUIDPrimaryKeyMixin, GUID


class Provider(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "provider"

    practice_id: Mapped[Any] = mapped_column(GUID(), ForeignKey("practice.id"), nullable=False)
    practice = relationship("Practice", back_populates="providers")

    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    middle_name: Mapped[str | None] = mapped_column(String(100))
    display_name: Mapped[str | None] = mapped_column(String(255))
    credentials: Mapped[str | None] = mapped_column(String(50))
    title: Mapped[str | None] = mapped_column(String(100))

    email: Mapped[str | None] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(20))

    npi: Mapped[str | None] = mapped_column(String(10))
    dea_number: Mapped[str | None] = mapped_column(String(20))
    state_license: Mapped[str | None] = mapped_column(String(50))
    license_state: Mapped[str | None] = mapped_column(String(2))
    taxonomy_code: Mapped[str | None] = mapped_column(String(20))

    specialties: Mapped[list[str]] = mapped_column(default=list)

    default_slot_duration: Mapped[int | None] = mapped_column(Integer, default=30)
    max_patients_per_day: Mapped[int | None] = mapped_column(Integer)
    accepts_new_patients: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    visit_types: Mapped[list[str]] = mapped_column(default=list)
    photo_url: Mapped[str | None] = mapped_column(String(500))

    metadata_: Mapped[dict[str, Any] | None] = mapped_column("metadata", default=dict)

    ehr_provider_id: Mapped[str | None] = mapped_column(String(100))
    ehr_system: Mapped[str | None] = mapped_column(String(50))

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    appointments = relationship("Appointment", back_populates="provider")
    availability_templates = relationship(
        "AvailabilityTemplate", back_populates="provider", cascade="all, delete-orphan"
    )
    availability_overrides = relationship(
        "AvailabilityOverride", back_populates="provider", cascade="all, delete-orphan"
    )
    patients_primary = relationship(
        "Patient", back_populates="primary_care_provider", foreign_keys="Patient.primary_care_provider_id"
    )
    patients_preferred = relationship(
        "Patient", back_populates="preferred_provider", foreign_keys="Patient.preferred_provider_id"
    )
    leads_preferred = relationship(
        "Lead", back_populates="preferred_provider", foreign_keys="Lead.preferred_provider_id"
    )
    calendar_integrations = relationship(
        "CalendarIntegration", back_populates="provider", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("idx_provider_practice", "practice_id"),
        Index("idx_provider_npi", "npi"),
    )

    def __repr__(self) -> str:
        return f"Provider(id={self.id}, name={self.first_name!r} {self.last_name!r})"
