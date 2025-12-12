from __future__ import annotations

from datetime import date, datetime
from typing import Any

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import (
    Base,
    InsuranceFitStatusEnum,
    LeadStatus,
    LeadStatusEnum,
    PipelineStage,
    PipelineStageEnum,
    Source,
    SourceEnum,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
    Urgency,
    UrgencyEnum,
    GUID,
)


class Lead(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "lead"

    practice_id: Mapped[Any] = mapped_column(GUID(), ForeignKey("practice.id"), nullable=False)
    practice = relationship("Practice", back_populates="leads")

    session_id: Mapped[str | None] = mapped_column(String(100))
    source: Mapped[Source] = mapped_column(SourceEnum, nullable=False)
    source_detail: Mapped[str | None] = mapped_column(String(255))
    channel: Mapped[str | None] = mapped_column(String(20))

    first_name: Mapped[str | None] = mapped_column(String(100))
    last_name: Mapped[str | None] = mapped_column(String(100))
    full_name: Mapped[str | None] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(20))
    email: Mapped[str | None] = mapped_column(String(255))

    date_of_birth: Mapped[date | None] = mapped_column(Date)
    insurance_carrier: Mapped[str | None] = mapped_column(String(255))
    insurance_plan_type: Mapped[str | None] = mapped_column(String(50))
    insurance_fit_status: Mapped[Any | None] = mapped_column(InsuranceFitStatusEnum)

    patient_type: Mapped[str | None] = mapped_column(String(20))
    request_type: Mapped[str | None] = mapped_column(String(50))
    visit_type_requested: Mapped[str | None] = mapped_column(String(100))
    reason_for_visit: Mapped[str | None] = mapped_column(Text)
    urgency: Mapped[Urgency] = mapped_column(UrgencyEnum, default=Urgency.routine, nullable=False)
    preferred_date: Mapped[date | None] = mapped_column(Date)
    preferred_time_of_day: Mapped[str | None] = mapped_column(String(20))
    preferred_provider_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("provider.id"))
    preferred_provider = relationship("Provider", back_populates="leads_preferred")

    company_name: Mapped[str | None] = mapped_column(String(255))
    job_title: Mapped[str | None] = mapped_column(String(255))
    job_description: Mapped[str | None] = mapped_column(Text)
    budget_range: Mapped[str | None] = mapped_column(String(100))
    decision_timeframe: Mapped[str | None] = mapped_column(String(100))

    qualification_status: Mapped[LeadStatus] = mapped_column(
        LeadStatusEnum, default=LeadStatus.new, nullable=False
    )
    qualification_score: Mapped[int | None] = mapped_column(Integer)
    qualification_checklist: Mapped[dict[str, Any]] = mapped_column(default=dict)
    disqualification_reason: Mapped[str | None] = mapped_column(String(255))

    pipeline_stage: Mapped[PipelineStage] = mapped_column(
        PipelineStageEnum, default=PipelineStage.new, nullable=False
    )

    next_action: Mapped[str | None] = mapped_column(String(255))
    next_action_due: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    assigned_to: Mapped[Any | None] = mapped_column(GUID())

    conversation_transcript: Mapped[list[Any]] = mapped_column(default=list)
    conversation_summary: Mapped[str | None] = mapped_column(Text)

    emergency_screen_triggered: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    emergency_screen_result: Mapped[str | None] = mapped_column(String(50))

    otp_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    identity_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    handoff_requested: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    handoff_queue: Mapped[str | None] = mapped_column(String(50))
    handoff_reason: Mapped[str | None] = mapped_column(Text)
    handoff_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    handoff_completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    handoff_completed_by: Mapped[Any | None] = mapped_column(GUID())

    converted_to_patient_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("patient.id"))
    converted_patient = relationship("Patient", foreign_keys=[converted_to_patient_id])
    converted_to_appointment_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("appointment.id"))
    converted_appointment = relationship("Appointment", foreign_keys=[converted_to_appointment_id])
    converted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    exported_to_crm: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    crm_system: Mapped[str | None] = mapped_column(String(50))
    crm_record_id: Mapped[str | None] = mapped_column(String(100))
    exported_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    duplicate_of_lead_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("lead.id"))
    duplicate_of_lead = relationship("Lead", remote_side="Lead.id")
    is_duplicate: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    metadata_: Mapped[dict[str, Any]] = mapped_column("metadata", default=dict)

    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_by: Mapped[Any | None] = mapped_column(GUID())
    updated_by: Mapped[Any | None] = mapped_column(GUID())

    appointments = relationship("Appointment", back_populates="lead")
    communication_logs = relationship("CommunicationLog", back_populates="lead")
    tasks = relationship("Task", back_populates="lead")
    conversation_sessions = relationship("ConversationSession", back_populates="lead")
    patients = relationship("Patient", back_populates="source_lead", foreign_keys="Patient.lead_id")

    __table_args__ = (
        Index("idx_lead_practice", "practice_id"),
        Index("idx_lead_phone", "phone"),
        Index("idx_lead_email", "email"),
        Index("idx_lead_status", "qualification_status"),
        Index("idx_lead_pipeline", "pipeline_stage"),
        Index("idx_lead_source", "source"),
        Index("idx_lead_created", "created_at"),
        Index("idx_lead_next_action", "next_action_due"),
    )

    def __repr__(self) -> str:
        return f"Lead(id={self.id}, source={self.source}, status={self.qualification_status})"
