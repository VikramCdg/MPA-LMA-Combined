from __future__ import annotations

from datetime import date, datetime
from typing import Optional
from uuid import UUID

from pydantic import Field, field_validator

from .common import BaseSchema, TimestampMixin, _normalize_phone


class PatientBase(BaseSchema):
    practice_id: UUID
    first_name: str
    last_name: str
    middle_name: Optional[str] = None
    preferred_name: Optional[str] = None
    date_of_birth: date
    gender: Optional[str] = None
    sex_assigned_at_birth: Optional[str] = None
    pronouns: Optional[str] = None

    phone_mobile: Optional[str] = None
    phone_home: Optional[str] = None
    phone_work: Optional[str] = None
    phone_preferred: str = "mobile"
    email: Optional[str] = None
    contact_preference: str = "phone"

    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None
    country: str = "USA"

    emergency_contact_name: Optional[str] = None
    emergency_contact_relationship: Optional[str] = None
    emergency_contact_phone: Optional[str] = None

    responsible_party_name: Optional[str] = None
    responsible_party_relationship: Optional[str] = None
    responsible_party_phone: Optional[str] = None
    responsible_party_email: Optional[str] = None

    insurance_carrier_id: Optional[UUID] = None
    insurance_carrier_name: Optional[str] = None
    insurance_plan_type: Optional[str] = None
    insurance_member_id: Optional[str] = None
    insurance_group_number: Optional[str] = None
    insurance_subscriber_name: Optional[str] = None
    insurance_subscriber_dob: Optional[date] = None
    insurance_subscriber_relationship: Optional[str] = None
    insurance_effective_date: Optional[date] = None
    insurance_termination_date: Optional[date] = None
    insurance_secondary: Optional[dict] = None
    insurance_last_verified: Optional[datetime] = None
    insurance_verification_status: Optional[str] = None
    insurance_copay_amount: Optional[float] = None
    insurance_deductible_remaining: Optional[float] = None

    primary_care_provider_id: Optional[UUID] = None
    allergies: list[str] = Field(default_factory=list)
    medications: list[dict] = Field(default_factory=list)
    conditions: list[str] = Field(default_factory=list)
    pharmacy_name: Optional[str] = None
    pharmacy_phone: Optional[str] = None
    pharmacy_address: Optional[str] = None

    preferred_language: str = "en"
    needs_interpreter: bool = False
    preferred_provider_id: Optional[UUID] = None

    consent_sms: bool = False
    consent_email: bool = False
    consent_voice: bool = False
    consent_date: Optional[datetime] = None

    portal_registered: bool = False
    portal_username: Optional[str] = None
    portal_last_login: Optional[datetime] = None

    lead_id: Optional[UUID] = None
    source: Optional[str] = None
    source_detail: Optional[str] = None

    ehr_patient_id: Optional[str] = None
    ehr_system: Optional[str] = None
    ehr_last_sync: Optional[datetime] = None

    metadata: dict = Field(default_factory=dict)
    patient_status: str = "active"
    is_deleted: bool = False
    created_by: Optional[UUID] = None
    updated_by: Optional[UUID] = None
    no_show_count: int = 0
    cancel_count: int = 0
    is_verified: bool = False
    verified_at: Optional[datetime] = None
    verified_by: Optional[UUID] = None

    @field_validator(
        "phone_mobile",
        "phone_home",
        "phone_work",
        "emergency_contact_phone",
        "responsible_party_phone",
        "pharmacy_phone",
    )
    @classmethod
    def normalize_phone(cls, v: Optional[str]) -> Optional[str]:
        return _normalize_phone(v)


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseSchema):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    preferred_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    phone_mobile: Optional[str] = None
    phone_home: Optional[str] = None
    phone_work: Optional[str] = None
    email: Optional[str] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None
    insurance_carrier_id: Optional[UUID] = None
    insurance_carrier_name: Optional[str] = None
    insurance_plan_type: Optional[str] = None
    insurance_member_id: Optional[str] = None
    insurance_group_number: Optional[str] = None
    insurance_subscriber_name: Optional[str] = None
    insurance_subscriber_dob: Optional[date] = None
    insurance_subscriber_relationship: Optional[str] = None
    insurance_effective_date: Optional[date] = None
    insurance_termination_date: Optional[date] = None
    insurance_secondary: Optional[dict] = None
    insurance_last_verified: Optional[datetime] = None
    insurance_verification_status: Optional[str] = None
    insurance_copay_amount: Optional[float] = None
    insurance_deductible_remaining: Optional[float] = None
    allergies: Optional[list[str]] = None
    medications: Optional[list[dict]] = None
    conditions: Optional[list[str]] = None
    portal_registered: Optional[bool] = None
    metadata: Optional[dict] = None
    patient_status: Optional[str] = None
    consent_sms: Optional[bool] = None
    consent_email: Optional[bool] = None
    consent_voice: Optional[bool] = None
    consent_date: Optional[datetime] = None
    preferred_provider_id: Optional[UUID] = None
    preferred_language: Optional[str] = None
    needs_interpreter: Optional[bool] = None
    is_deleted: Optional[bool] = None
    is_verified: Optional[bool] = None
    verified_at: Optional[datetime] = None
    verified_by: Optional[UUID] = None
    no_show_count: Optional[int] = None
    cancel_count: Optional[int] = None


class PatientRead(PatientBase, TimestampMixin):
    id: UUID
