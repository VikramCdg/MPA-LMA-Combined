from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import Field

from app.models.base import AppointmentStatus, Source
from .common import BaseSchema, TimestampMixin


class AppointmentBase(BaseSchema):
    patient_id: UUID
    provider_id: UUID
    scheduled_datetime: datetime
    duration_minutes: int = 30
    location_type: str = "in_person"
    location_name: Optional[str] = None
    location_address: Optional[str] = None
    telehealth_link: Optional[str] = None
    visit_type: str
    visit_type_id: Optional[UUID] = None
    reason_for_visit: Optional[str] = None
    status: AppointmentStatus = AppointmentStatus.scheduled
    confirmation_status: Optional[str] = None
    confirmed_at: Optional[datetime] = None
    confirmed_via: Optional[str] = None
    requires_approval: bool = False
    approved_by: Optional[UUID] = None
    approved_at: Optional[datetime] = None
    approval_notes: Optional[str] = None
    original_appointment_id: Optional[UUID] = None
    checked_in_at: Optional[datetime] = None
    checked_in_by: Optional[str] = None
    completed_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    cancellation_reason: Optional[str] = None
    cancelled_by: Optional[str] = None
    rescheduled_from_id: Optional[UUID] = None
    rescheduled_to_id: Optional[UUID] = None
    marked_no_show_at: Optional[datetime] = None
    no_show_follow_up_status: Optional[str] = None
    reminder_24hr_sent: bool = False
    reminder_24hr_sent_at: Optional[datetime] = None
    reminder_2hr_sent: bool = False
    reminder_2hr_sent_at: Optional[datetime] = None
    pre_visit_forms_sent: bool = False
    pre_visit_forms_completed: bool = False
    pre_visit_instructions: Optional[str] = None
    insurance_carrier: Optional[str] = None
    insurance_plan_type: Optional[str] = None
    insurance_verified: bool = False
    insurance_copay: Optional[float] = None
    insurance_authorization_number: Optional[str] = None
    payment_collected: bool = False
    payment_amount: Optional[float] = None
    payment_method: Optional[str] = None
    payment_transaction_id: Optional[str] = None
    vitals_at_check_in: Optional[dict] = None
    clinical_notes: Optional[str] = None
    source: Optional[Source] = None
    source_detail: Optional[str] = None
    is_recurring: bool = False
    recurrence_rule: Optional[str] = None
    recurrence_parent_id: Optional[UUID] = None
    ehr_appointment_id: Optional[str] = None
    ehr_system: Optional[str] = None
    ehr_last_sync: Optional[datetime] = None
    metadata: dict = Field(default_factory=dict)
    is_deleted: bool = False
    created_by: Optional[UUID] = None
    updated_by: Optional[UUID] = None


class AppointmentCreate(AppointmentBase):
    practice_id: UUID
    lead_id: Optional[UUID] = None
    source: Source = Source.manual


class AppointmentUpdate(BaseSchema):
    status: Optional[AppointmentStatus] = None
    scheduled_datetime: Optional[datetime] = None
    duration_minutes: Optional[int] = None
    location_type: Optional[str] = None
    location_name: Optional[str] = None
    telehealth_link: Optional[str] = None
    confirmation_status: Optional[str] = None
    cancelled_at: Optional[datetime] = None
    cancellation_reason: Optional[str] = None
    rescheduled_to_id: Optional[UUID] = None
    reminder_24hr_sent: Optional[bool] = None
    reminder_2hr_sent: Optional[bool] = None
    pre_visit_forms_sent: Optional[bool] = None
    pre_visit_forms_completed: Optional[bool] = None
    insurance_verified: Optional[bool] = None
    insurance_copay: Optional[float] = None
    payment_collected: Optional[bool] = None
    payment_amount: Optional[float] = None
    metadata: Optional[dict] = None


class AppointmentRead(AppointmentBase, TimestampMixin):
    id: UUID
    practice_id: UUID
    lead_id: Optional[UUID] = None
