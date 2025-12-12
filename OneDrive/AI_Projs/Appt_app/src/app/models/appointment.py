from __future__ import annotations

from datetime import date, datetime, time
from typing import Any

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, Integer, Numeric, String, Text, Time, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import (
    AppointmentStatus,
    AppointmentStatusEnum,
    Base,
    GUID,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
)


class Appointment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "appointment"

    practice_id: Mapped[Any] = mapped_column(GUID(), ForeignKey("practice.id"), nullable=False)
    practice = relationship("Practice", back_populates="appointments")

    patient_id: Mapped[Any] = mapped_column(GUID(), ForeignKey("patient.id"), nullable=False)
    patient = relationship("Patient", back_populates="appointments")

    provider_id: Mapped[Any] = mapped_column(GUID(), ForeignKey("provider.id"), nullable=False)
    provider = relationship("Provider", back_populates="appointments")

    lead_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("lead.id"))
    lead = relationship("Lead", back_populates="appointments")

    scheduled_datetime: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=30, nullable=False)

    location_type: Mapped[str | None] = mapped_column(String(20), default="in_person")
    location_name: Mapped[str | None] = mapped_column(String(255))
    location_address: Mapped[str | None] = mapped_column(String(500))
    telehealth_link: Mapped[str | None] = mapped_column(String(500))

    visit_type: Mapped[str] = mapped_column(String(100), nullable=False)
    visit_type_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("visit_type.id"))
    visit_type_ref = relationship("VisitType", back_populates="appointments")
    reason_for_visit: Mapped[str | None] = mapped_column(Text)

    status: Mapped[AppointmentStatus] = mapped_column(
        AppointmentStatusEnum, default=AppointmentStatus.scheduled, nullable=False
    )
    confirmation_status: Mapped[str | None] = mapped_column(String(50))
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    confirmed_via: Mapped[str | None] = mapped_column(String(20))

    checked_in_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    checked_in_by: Mapped[str | None] = mapped_column(String(50))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    cancellation_reason: Mapped[str | None] = mapped_column(String(255))
    cancelled_by: Mapped[str | None] = mapped_column(String(50))
    rescheduled_from_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("appointment.id"))
    rescheduled_to_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("appointment.id"))
    rescheduled_from = relationship("Appointment", remote_side="Appointment.id", foreign_keys=[rescheduled_from_id])
    rescheduled_to = relationship("Appointment", remote_side="Appointment.id", foreign_keys=[rescheduled_to_id])

    marked_no_show_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    no_show_follow_up_status: Mapped[str | None] = mapped_column(String(50))

    reminder_24hr_sent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reminder_24hr_sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    reminder_2hr_sent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reminder_2hr_sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    pre_visit_forms_sent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    pre_visit_forms_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    pre_visit_instructions: Mapped[str | None] = mapped_column(Text)

    insurance_carrier: Mapped[str | None] = mapped_column(String(255))
    insurance_plan_type: Mapped[str | None] = mapped_column(String(50))
    insurance_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    insurance_copay: Mapped[Any | None] = mapped_column(Numeric(10, 2))
    insurance_authorization_number: Mapped[str | None] = mapped_column(String(100))

    payment_collected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    payment_amount: Mapped[Any | None] = mapped_column(Numeric(10, 2))
    payment_method: Mapped[str | None] = mapped_column(String(50))
    payment_transaction_id: Mapped[str | None] = mapped_column(String(100))

    vitals_at_check_in: Mapped[dict[str, Any] | None] = mapped_column(default=None)
    clinical_notes: Mapped[str | None] = mapped_column(Text)

    source: Mapped[str | None] = mapped_column(String(50))
    source_detail: Mapped[str | None] = mapped_column(String(255))

    is_recurring: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    recurrence_rule: Mapped[str | None] = mapped_column(String(255))
    recurrence_parent_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("appointment.id"))
    recurrence_parent = relationship(
        "Appointment", remote_side="Appointment.id", foreign_keys=[recurrence_parent_id], post_update=True
    )

    ehr_appointment_id: Mapped[str | None] = mapped_column(String(100))
    ehr_system: Mapped[str | None] = mapped_column(String(50))
    ehr_last_sync: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    metadata_: Mapped[dict[str, Any] | None] = mapped_column("metadata", default=dict)

    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_by: Mapped[Any | None] = mapped_column(GUID())
    updated_by: Mapped[Any | None] = mapped_column(GUID())

    communication_logs = relationship("CommunicationLog", back_populates="appointment")
    tasks = relationship("Task", back_populates="appointment")

    __table_args__ = (
        Index("idx_appt_practice", "practice_id"),
        Index("idx_appt_patient", "patient_id"),
        Index("idx_appt_provider", "provider_id"),
        Index("idx_appt_datetime", "scheduled_datetime"),
        Index("idx_appt_status", "status"),
    )

    def __repr__(self) -> str:
        return f"Appointment(id={self.id}, patient_id={self.patient_id}, when={self.scheduled_datetime})"


class AvailabilityTemplate(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "availability_template"

    practice_id: Mapped[Any] = mapped_column(GUID(), ForeignKey("practice.id"), nullable=False)
    practice = relationship("Practice", back_populates="availability_templates")

    provider_id: Mapped[Any] = mapped_column(GUID(), ForeignKey("provider.id"), nullable=False)
    provider = relationship("Provider", back_populates="availability_templates")

    day_of_week: Mapped[int] = mapped_column(Integer, nullable=False)
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)

    location_type: Mapped[str | None] = mapped_column(String(20), default="in_person")
    location_name: Mapped[str | None] = mapped_column(String(255))

    visit_types_allowed: Mapped[list[str]] = mapped_column(default=list)
    new_patients_allowed: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    effective_from: Mapped[date | None] = mapped_column(Date)
    effective_to: Mapped[date | None] = mapped_column(Date)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    __table_args__ = (Index("idx_avail_template_provider", "provider_id"),)

    def __repr__(self) -> str:
        return f"AvailabilityTemplate(id={self.id}, provider_id={self.provider_id}, day={self.day_of_week})"


class AvailabilityOverride(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "availability_override"

    practice_id: Mapped[Any] = mapped_column(GUID(), ForeignKey("practice.id"), nullable=False)
    practice = relationship("Practice", back_populates="availability_overrides")

    provider_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("provider.id"))
    provider = relationship("Provider", back_populates="availability_overrides")

    override_date: Mapped[date] = mapped_column(Date, nullable=False)
    override_type: Mapped[str] = mapped_column(String(20), nullable=False)

    is_full_day_block: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    block_start_time: Mapped[time | None] = mapped_column(Time)
    block_end_time: Mapped[time | None] = mapped_column(Time)
    block_reason: Mapped[str | None] = mapped_column(String(255))

    add_start_time: Mapped[time | None] = mapped_column(Time)
    add_end_time: Mapped[time | None] = mapped_column(Time)

    __table_args__ = (Index("idx_avail_override_date", "override_date"),)

    def __repr__(self) -> str:
        return f"AvailabilityOverride(id={self.id}, date={self.override_date}, type={self.override_type})"


class SlotHold(UUIDPrimaryKeyMixin, Base):
    """
    Temporary hold to prevent double-booking during selection.
    """

    __tablename__ = "slot_hold"
    __table_args__ = (
        Index("idx_slot_hold_provider_time", "provider_id", "slot_datetime"),
        Index("idx_slot_hold_expires_at", "expires_at"),
    )

    provider_id: Mapped[Any] = mapped_column(GUID(), ForeignKey("provider.id"), nullable=False)
    slot_datetime: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    session_id: Mapped[str] = mapped_column(String(100), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), nullable=False)
