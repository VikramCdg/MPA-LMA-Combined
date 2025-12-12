from __future__ import annotations

from datetime import date, datetime
from typing import Any

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin, UUIDPrimaryKeyMixin, GUID


class Patient(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "patient"

    practice_id: Mapped[Any] = mapped_column(GUID(), ForeignKey("practice.id"), nullable=False)
    practice = relationship("Practice", back_populates="patients")

    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    middle_name: Mapped[str | None] = mapped_column(String(100))
    preferred_name: Mapped[str | None] = mapped_column(String(100))
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)
    gender: Mapped[str | None] = mapped_column(String(20))
    sex_assigned_at_birth: Mapped[str | None] = mapped_column(String(20))
    pronouns: Mapped[str | None] = mapped_column(String(50))

    phone_mobile: Mapped[str | None] = mapped_column(String(20))
    phone_home: Mapped[str | None] = mapped_column(String(20))
    phone_work: Mapped[str | None] = mapped_column(String(20))
    phone_preferred: Mapped[str | None] = mapped_column(String(10), default="mobile")
    email: Mapped[str | None] = mapped_column(String(255))
    contact_preference: Mapped[str | None] = mapped_column(String(20), default="phone")

    address_line1: Mapped[str | None] = mapped_column(String(255))
    address_line2: Mapped[str | None] = mapped_column(String(100))
    city: Mapped[str | None] = mapped_column(String(100))
    state: Mapped[str | None] = mapped_column(String(50))
    zip: Mapped[str | None] = mapped_column(String(20))
    country: Mapped[str | None] = mapped_column(String(50), default="USA")

    emergency_contact_name: Mapped[str | None] = mapped_column(String(255))
    emergency_contact_relationship: Mapped[str | None] = mapped_column(String(50))
    emergency_contact_phone: Mapped[str | None] = mapped_column(String(20))

    responsible_party_name: Mapped[str | None] = mapped_column(String(255))
    responsible_party_relationship: Mapped[str | None] = mapped_column(String(50))
    responsible_party_phone: Mapped[str | None] = mapped_column(String(20))
    responsible_party_email: Mapped[str | None] = mapped_column(String(255))

    insurance_carrier_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("insurance_carrier.id"))
    insurance_carrier = relationship("InsuranceCarrier", back_populates="patients")
    insurance_carrier_name: Mapped[str | None] = mapped_column(String(255))
    insurance_plan_type: Mapped[str | None] = mapped_column(String(50))
    insurance_member_id: Mapped[str | None] = mapped_column(String(100))
    insurance_group_number: Mapped[str | None] = mapped_column(String(100))
    insurance_subscriber_name: Mapped[str | None] = mapped_column(String(255))
    insurance_subscriber_dob: Mapped[date | None] = mapped_column(Date)
    insurance_subscriber_relationship: Mapped[str | None] = mapped_column(String(50))
    insurance_effective_date: Mapped[date | None] = mapped_column(Date)
    insurance_termination_date: Mapped[date | None] = mapped_column(Date)
    insurance_secondary: Mapped[dict[str, Any] | None] = mapped_column(default=None)

    insurance_last_verified: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    insurance_verification_status: Mapped[str | None] = mapped_column(String(50))
    insurance_copay_amount: Mapped[Any | None] = mapped_column(Numeric(10, 2))
    insurance_deductible_remaining: Mapped[Any | None] = mapped_column(Numeric(10, 2))

    primary_care_provider_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("provider.id"))
    primary_care_provider = relationship(
        "Provider", back_populates="patients_primary", foreign_keys=[primary_care_provider_id]
    )
    allergies: Mapped[list[str]] = mapped_column(default=list)
    medications: Mapped[list[Any]] = mapped_column(default=list)
    conditions: Mapped[list[str]] = mapped_column(default=list)
    pharmacy_name: Mapped[str | None] = mapped_column(String(255))
    pharmacy_phone: Mapped[str | None] = mapped_column(String(20))
    pharmacy_address: Mapped[str | None] = mapped_column(String(500))

    preferred_language: Mapped[str | None] = mapped_column(String(10), default="en")
    needs_interpreter: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    preferred_provider_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("provider.id"))
    preferred_provider = relationship(
        "Provider", back_populates="patients_preferred", foreign_keys=[preferred_provider_id]
    )

    consent_sms: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    consent_email: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    consent_voice: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    consent_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    portal_registered: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    portal_username: Mapped[str | None] = mapped_column(String(255))
    portal_last_login: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    lead_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("lead.id"))
    source_lead = relationship("Lead", back_populates="patients", foreign_keys=[lead_id])
    source: Mapped[str | None] = mapped_column(String(50))
    source_detail: Mapped[str | None] = mapped_column(String(255))

    ehr_patient_id: Mapped[str | None] = mapped_column(String(100))
    ehr_system: Mapped[str | None] = mapped_column(String(50))
    ehr_last_sync: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    metadata_: Mapped[dict[str, Any] | None] = mapped_column("metadata", default=dict)

    patient_status: Mapped[str | None] = mapped_column(String(50), default="active")
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_by: Mapped[Any | None] = mapped_column(GUID())
    updated_by: Mapped[Any | None] = mapped_column(GUID())

    appointments = relationship("Appointment", back_populates="patient")
    communication_logs = relationship("CommunicationLog", back_populates="patient")
    tasks = relationship("Task", back_populates="patient")

    __table_args__ = (
        Index("idx_patient_practice", "practice_id"),
        Index("idx_patient_dob", "date_of_birth"),
        Index("idx_patient_phone", "phone_mobile"),
        Index("idx_patient_email", "email"),
        Index("idx_patient_ehr_id", "ehr_patient_id"),
        Index("idx_patient_name", "last_name", "first_name"),
    )

    def __repr__(self) -> str:
        return f"Patient(id={self.id}, name={self.first_name!r} {self.last_name!r})"
