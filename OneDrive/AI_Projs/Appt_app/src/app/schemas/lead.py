from __future__ import annotations

from datetime import date, datetime
from typing import Optional
from uuid import UUID

from pydantic import Field, field_validator

from app.models.base import (
    InsuranceFitStatus,
    LeadStatus,
    PipelineStage,
    Source,
    Urgency,
)
from .common import BaseSchema, TimestampMixin, _normalize_phone


class LeadBase(BaseSchema):
    source: Source
    source_detail: Optional[str] = None
    channel: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    date_of_birth: Optional[date] = None
    insurance_carrier: Optional[str] = None
    insurance_plan_type: Optional[str] = None
    insurance_fit_status: InsuranceFitStatus = InsuranceFitStatus.pending
    patient_type: Optional[str] = None
    request_type: Optional[str] = None
    visit_type_requested: Optional[str] = None
    reason_for_visit: Optional[str] = None
    urgency: Urgency = Urgency.routine
    preferred_date: Optional[date] = None
    preferred_time_of_day: Optional[str] = None
    preferred_provider_id: Optional[UUID] = None
    company_name: Optional[str] = None
    job_title: Optional[str] = None
    job_description: Optional[str] = None
    budget_range: Optional[str] = None
    decision_timeframe: Optional[str] = None
    qualification_status: LeadStatus = LeadStatus.new
    qualification_score: Optional[int] = None
    qualification_checklist: dict = Field(default_factory=dict)
    disqualification_reason: Optional[str] = None
    pipeline_stage: PipelineStage = PipelineStage.new
    next_action: Optional[str] = None
    next_action_due: Optional[datetime] = None
    assigned_to: Optional[UUID] = None
    contact_attempt_count: int = 0
    last_contact_attempt_at: Optional[datetime] = None
    duplicate_of_id: Optional[UUID] = None
    conversation_transcript: list[dict] = Field(default_factory=list)
    conversation_summary: Optional[str] = None
    emergency_screen_triggered: bool = False
    emergency_screen_result: Optional[str] = None
    otp_verified: bool = False
    identity_verified: bool = False
    handoff_requested: bool = False
    handoff_queue: Optional[str] = None
    handoff_reason: Optional[str] = None
    handoff_completed: bool = False
    handoff_completed_at: Optional[datetime] = None
    handoff_completed_by: Optional[UUID] = None
    converted_to_patient_id: Optional[UUID] = None
    converted_to_appointment_id: Optional[UUID] = None
    converted_at: Optional[datetime] = None
    exported_to_crm: bool = False
    crm_system: Optional[str] = None
    crm_record_id: Optional[str] = None
    exported_at: Optional[datetime] = None
    duplicate_of_lead_id: Optional[UUID] = None
    is_duplicate: bool = False
    metadata: dict = Field(default_factory=dict)
    is_deleted: bool = False
    created_by: Optional[UUID] = None
    updated_by: Optional[UUID] = None

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, v: Optional[str]) -> Optional[str]:
        return _normalize_phone(v)


class LeadCreate(LeadBase):
    practice_id: UUID
    session_id: Optional[str] = None


class LeadUpdate(BaseSchema):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    qualification_status: Optional[LeadStatus] = None
    pipeline_stage: Optional[PipelineStage] = None
    next_action: Optional[str] = None
    next_action_due: Optional[datetime] = None
    assigned_to: Optional[UUID] = None
    qualification_score: Optional[int] = None
    reason_for_visit: Optional[str] = None
    urgency: Optional[Urgency] = None
    visit_type_requested: Optional[str] = None
    insurance_fit_status: Optional[InsuranceFitStatus] = None
    metadata: Optional[dict] = None
    handoff_requested: Optional[bool] = None
    handoff_queue: Optional[str] = None
    handoff_reason: Optional[str] = None
    exported_to_crm: Optional[bool] = None
    crm_system: Optional[str] = None
    crm_record_id: Optional[str] = None


class LeadRead(LeadBase, TimestampMixin):
    id: UUID
    practice_id: UUID
