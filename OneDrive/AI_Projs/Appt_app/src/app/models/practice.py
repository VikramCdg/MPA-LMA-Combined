from __future__ import annotations

from typing import Any

from sqlalchemy import Boolean, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import (
    Base,
    BusinessMode,
    BusinessModeEnum,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
    GUID,
)


def default_hours() -> dict[str, Any]:
    return {
        "monday": {"open": "08:00", "close": "17:00", "is_open": True},
        "tuesday": {"open": "08:00", "close": "17:00", "is_open": True},
        "wednesday": {"open": "08:00", "close": "17:00", "is_open": True},
        "thursday": {"open": "08:00", "close": "17:00", "is_open": True},
        "friday": {"open": "08:00", "close": "17:00", "is_open": True},
        "saturday": {"open": "09:00", "close": "12:00", "is_open": False},
        "sunday": {"is_open": False},
    }


def default_settings() -> dict[str, Any]:
    return {
        "otp_enabled": True,
        "demo_mode": False,
        "default_appointment_duration": 30,
        "booking_lead_time_hours": 2,
        "cancellation_window_hours": 24,
        "allow_same_day_booking": True,
        "require_insurance_for_new": True,
        "languages": ["en"],
        "sms_enabled": True,
        "email_enabled": True,
    }


class Practice(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "practice"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    business_mode: Mapped[BusinessMode] = mapped_column(
        BusinessModeEnum, default=BusinessMode.healthcare, nullable=False
    )
    domain_type: Mapped[str | None] = mapped_column(String(50), default="medical_practice")

    phone: Mapped[str | None] = mapped_column(String(20))
    fax: Mapped[str | None] = mapped_column(String(20))
    email: Mapped[str | None] = mapped_column(String(255))
    website: Mapped[str | None] = mapped_column(String(255))

    address_line1: Mapped[str | None] = mapped_column(String(255))
    address_line2: Mapped[str | None] = mapped_column(String(100))
    city: Mapped[str | None] = mapped_column(String(100))
    state: Mapped[str | None] = mapped_column(String(50))
    zip: Mapped[str | None] = mapped_column(String(20))
    country: Mapped[str | None] = mapped_column(String(50), default="USA")
    timezone: Mapped[str | None] = mapped_column(String(50), default="America/New_York")

    npi: Mapped[str | None] = mapped_column(String(10))
    tax_id: Mapped[str | None] = mapped_column(String(20))
    taxonomy_code: Mapped[str | None] = mapped_column(String(20))

    hours: Mapped[dict[str, Any] | None] = mapped_column(default=default_hours)
    logo_url: Mapped[str | None] = mapped_column(String(500))
    primary_color: Mapped[str | None] = mapped_column(String(7), default="#2563EB")
    settings: Mapped[dict[str, Any] | None] = mapped_column(default=default_settings)
    metadata_: Mapped[dict[str, Any] | None] = mapped_column("metadata", default=dict)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    providers = relationship("Provider", back_populates="practice", cascade="all, delete-orphan")
    patients = relationship("Patient", back_populates="practice", cascade="all, delete-orphan")
    leads = relationship("Lead", back_populates="practice", cascade="all, delete-orphan")
    appointments = relationship("Appointment", back_populates="practice", cascade="all, delete-orphan")
    staff = relationship("Staff", back_populates="practice", cascade="all, delete-orphan")
    visit_types = relationship("VisitType", back_populates="practice", cascade="all, delete-orphan")
    insurance_carriers = relationship(
        "InsuranceCarrier", back_populates="practice", cascade="all, delete-orphan"
    )
    availability_templates = relationship(
        "AvailabilityTemplate", back_populates="practice", cascade="all, delete-orphan"
    )
    availability_overrides = relationship(
        "AvailabilityOverride", back_populates="practice", cascade="all, delete-orphan"
    )
    communication_logs = relationship(
        "CommunicationLog", back_populates="practice", cascade="all, delete-orphan"
    )
    tasks = relationship("Task", back_populates="practice", cascade="all, delete-orphan")
    faqs = relationship("FAQ", back_populates="practice", cascade="all, delete-orphan")
    conversation_sessions = relationship(
        "ConversationSession", back_populates="practice", cascade="all, delete-orphan"
    )
    calendar_integrations = relationship(
        "CalendarIntegration", back_populates="practice", cascade="all, delete-orphan"
    )
    audit_logs = relationship("AuditLog", back_populates="practice", cascade="all, delete-orphan")

    __table_args__ = (Index("idx_practice_name", "name"),)

    def __repr__(self) -> str:
        return f"Practice(id={self.id}, name={self.name!r})"


class InsuranceCarrier(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "insurance_carrier"

    practice_id: Mapped[Any] = mapped_column(GUID(), ForeignKey("practice.id"), nullable=False)
    practice = relationship("Practice", back_populates="insurance_carriers")

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    aliases: Mapped[list[str]] = mapped_column(default=list)
    is_accepted: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    accepted_plan_types: Mapped[list[str]] = mapped_column(default=list)
    rejected_plan_types: Mapped[list[str]] = mapped_column(default=list)
    payer_id: Mapped[str | None] = mapped_column(String(50))
    notes: Mapped[str | None] = mapped_column(String)
    metadata_: Mapped[dict[str, Any] | None] = mapped_column("metadata", default=dict)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    patients = relationship("Patient", back_populates="insurance_carrier")

    __table_args__ = (Index("idx_insurance_practice", "practice_id"),)

    def __repr__(self) -> str:
        return f"InsuranceCarrier(id={self.id}, name={self.name!r})"


class VisitType(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "visit_type"

    practice_id: Mapped[Any] = mapped_column(GUID(), ForeignKey("practice.id"), nullable=False)
    practice = relationship("Practice", back_populates="visit_types")

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    code: Mapped[str | None] = mapped_column(String(50))
    description: Mapped[str | None] = mapped_column(String)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=30, nullable=False)

    available_for_new_patients: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    available_for_existing_patients: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    available_telehealth: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    requires_referral: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    requires_authorization: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    same_day_allowed: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    advance_booking_days_max: Mapped[int | None] = mapped_column(Integer, default=90)

    patient_instructions: Mapped[str | None] = mapped_column(String)
    pre_visit_forms: Mapped[list[str]] = mapped_column(default=list)

    default_cpt_codes: Mapped[list[str]] = mapped_column(default=list)
    display_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    color: Mapped[str | None] = mapped_column(String(7))
    metadata_: Mapped[dict[str, Any] | None] = mapped_column("metadata", default=dict)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    appointments = relationship("Appointment", back_populates="visit_type_ref")

    __table_args__ = (Index("idx_visit_type_practice", "practice_id"),)

    def __repr__(self) -> str:
        return f"VisitType(id={self.id}, name={self.name!r})"


class FAQ(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "faq"

    practice_id: Mapped[Any] = mapped_column(GUID(), ForeignKey("practice.id"), nullable=False)
    practice = relationship("Practice", back_populates="faqs")

    question: Mapped[str] = mapped_column(String(500), nullable=False)
    answer: Mapped[str] = mapped_column(String, nullable=False)
    keywords: Mapped[list[str]] = mapped_column(default=list)
    category: Mapped[str | None] = mapped_column(String(100))
    display_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    __table_args__ = (Index("idx_faq_practice", "practice_id"),)

    def __repr__(self) -> str:
        return f"FAQ(id={self.id}, question={self.question!r})"
