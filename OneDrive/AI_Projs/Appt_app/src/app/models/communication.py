from __future__ import annotations

from typing import Any

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, Integer, String, Text, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin, UUIDPrimaryKeyMixin, GUID


class CommunicationLog(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "communication_log"

    practice_id: Mapped[Any] = mapped_column(GUID(), ForeignKey("practice.id"), nullable=False)
    practice = relationship("Practice", back_populates="communication_logs")

    patient_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("patient.id"))
    patient = relationship("Patient", back_populates="communication_logs")
    lead_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("lead.id"))
    lead = relationship("Lead", back_populates="communication_logs")
    appointment_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("appointment.id"))
    appointment = relationship("Appointment", back_populates="communication_logs")

    direction: Mapped[str] = mapped_column(String(10), nullable=False)
    channel: Mapped[str] = mapped_column(String(20), nullable=False)

    from_address: Mapped[str | None] = mapped_column(String(255))
    to_address: Mapped[str | None] = mapped_column(String(255))

    subject: Mapped[str | None] = mapped_column(String(500))
    content: Mapped[str | None] = mapped_column(Text)
    content_type: Mapped[str | None] = mapped_column(String(50))

    call_duration_seconds: Mapped[int | None] = mapped_column(Integer)
    call_recording_url: Mapped[str | None] = mapped_column(String(500))
    call_transcript: Mapped[str | None] = mapped_column(Text)
    voicemail: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    status: Mapped[str | None] = mapped_column(String(50))
    status_detail: Mapped[str | None] = mapped_column(String(255))

    template_id: Mapped[str | None] = mapped_column(String(100))
    automation_trigger: Mapped[str | None] = mapped_column(String(100))

    external_message_id: Mapped[str | None] = mapped_column(String(255))
    metadata_: Mapped[dict[str, Any] | None] = mapped_column("metadata", default=dict)

    created_by: Mapped[Any | None] = mapped_column(GUID())

    __table_args__ = (
        Index("idx_comm_patient", "patient_id"),
        Index("idx_comm_lead", "lead_id"),
        Index("idx_comm_appointment", "appointment_id"),
        Index("idx_comm_created", "created_at"),
    )

    def __repr__(self) -> str:
        return f"CommunicationLog(id={self.id}, channel={self.channel}, direction={self.direction})"


class Task(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "task"

    practice_id: Mapped[Any] = mapped_column(GUID(), ForeignKey("practice.id"), nullable=False)
    practice = relationship("Practice", back_populates="tasks")

    lead_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("lead.id"))
    lead = relationship("Lead", back_populates="tasks")
    patient_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("patient.id"))
    patient = relationship("Patient", back_populates="tasks")
    appointment_id: Mapped[Any | None] = mapped_column(GUID(), ForeignKey("appointment.id"))
    appointment = relationship("Appointment", back_populates="tasks")

    task_type: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    assigned_to: Mapped[Any | None] = mapped_column(GUID())

    due_date: Mapped[Any | None] = mapped_column(Date)
    due_time: Mapped[Any | None] = mapped_column(Time)
    due_datetime: Mapped[Any | None] = mapped_column(DateTime(timezone=True))

    status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False)
    completed_at: Mapped[Any | None] = mapped_column(DateTime(timezone=True))
    completed_by: Mapped[Any | None] = mapped_column(GUID())

    priority: Mapped[str] = mapped_column(String(20), default="normal", nullable=False)

    auto_generated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    trigger_event: Mapped[str | None] = mapped_column(String(100))

    metadata_: Mapped[dict[str, Any] | None] = mapped_column("metadata", default=dict)

    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_by: Mapped[Any | None] = mapped_column(GUID())

    __table_args__ = (
        Index("idx_task_assigned", "assigned_to"),
        Index("idx_task_due", "due_datetime"),
        Index("idx_task_lead", "lead_id"),
    )

    def __repr__(self) -> str:
        return f"Task(id={self.id}, title={self.title!r}, status={self.status})"
