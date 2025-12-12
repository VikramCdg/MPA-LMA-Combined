"""
Shared SQLAlchemy base classes, mixins, and enums.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Any

from sqlalchemy import JSON, DateTime, Enum as SqlEnum, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.types import CHAR, TypeDecorator


class GUID(TypeDecorator):
    """
    Platform-independent GUID/UUID column.

    Uses PostgreSQL UUID when available, otherwise stores as CHAR(36).
    """

    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql":
            return dialect.type_descriptor(PG_UUID(as_uuid=True))
        return dialect.type_descriptor(CHAR(36))

    def process_bind_param(self, value: Any, dialect) -> Any:  # type: ignore[override]
        if value is None:
            return value
        if isinstance(value, uuid.UUID):
            return str(value)
        return str(uuid.UUID(str(value)))

    def process_result_value(self, value: Any, dialect) -> Any:  # type: ignore[override]
        if value is None:
            return value
        return uuid.UUID(str(value))


class Base(DeclarativeBase):
    """Declarative base for all ORM models."""

    type_annotation_map = {
        dict[str, Any]: JSON,
        list[str]: JSON,
        list[Any]: JSON,
    }


class TimestampMixin:
    """Common created/updated timestamps."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class UUIDPrimaryKeyMixin:
    """UUID primary key that works across SQLite and Postgres."""

    id: Mapped[uuid.UUID] = mapped_column(
        GUID(), primary_key=True, default=uuid.uuid4
    )


# Enumerations
class BusinessMode(str, Enum):
    healthcare = "healthcare"
    lead_capture = "lead_capture"
    hybrid = "hybrid"


class LeadStatus(str, Enum):
    new = "new"
    contacted = "contacted"
    follow_up = "follow_up"
    qualified = "qualified"
    not_qualified = "not_qualified"
    converted = "converted"
    lost = "lost"


class PipelineStage(str, Enum):
    new = "new"
    contact_attempted = "contact_attempted"
    follow_up_needed = "follow_up_needed"
    qualified = "qualified"
    sent_to_crm = "sent_to_crm"
    converted = "converted"
    discarded = "discarded"


class AppointmentStatus(str, Enum):
    scheduled = "scheduled"
    confirmed = "confirmed"
    reminder_sent = "reminder_sent"
    checked_in = "checked_in"
    in_progress = "in_progress"
    completed = "completed"
    no_show = "no_show"
    cancelled = "cancelled"
    rescheduled = "rescheduled"


class InsuranceFitStatus(str, Enum):
    accepted = "accepted"
    not_accepted = "not_accepted"
    unclear = "unclear"
    pending = "pending"


class Urgency(str, Enum):
    emergency = "emergency"
    urgent = "urgent"
    routine = "routine"


class Source(str, Enum):
    chat = "chat"
    voice = "voice"
    manual = "manual"
    web_form = "web_form"
    import_ = "import"
    referral = "referral"


# Enum column helpers
BusinessModeEnum = SqlEnum(BusinessMode, name="business_mode")
LeadStatusEnum = SqlEnum(LeadStatus, name="lead_status")
PipelineStageEnum = SqlEnum(PipelineStage, name="pipeline_stage")
AppointmentStatusEnum = SqlEnum(AppointmentStatus, name="appointment_status")
InsuranceFitStatusEnum = SqlEnum(InsuranceFitStatus, name="insurance_fit_status")
UrgencyEnum = SqlEnum(Urgency, name="urgency")
SourceEnum = SqlEnum(Source, name="source")
