from __future__ import annotations

from typing import Optional
from uuid import UUID

from pydantic import Field

from .common import BaseSchema, TimestampMixin


class VisitTypeBase(BaseSchema):
    practice_id: UUID
    name: str
    code: Optional[str] = None
    description: Optional[str] = None
    duration_minutes: int = 30
    available_for_new_patients: bool = True
    available_for_existing_patients: bool = True
    available_telehealth: bool = False
    requires_referral: bool = False
    requires_authorization: bool = False
    same_day_allowed: bool = True
    advance_booking_days_max: int = 90
    patient_instructions: Optional[str] = None
    pre_visit_forms: list[str] = Field(default_factory=list)
    default_cpt_codes: list[str] = Field(default_factory=list)
    display_order: int = 0
    color: Optional[str] = None
    metadata: dict = Field(default_factory=dict)
    is_active: bool = True


class VisitTypeCreate(VisitTypeBase):
    pass


class VisitTypeUpdate(BaseSchema):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    duration_minutes: Optional[int] = None
    available_for_new_patients: Optional[bool] = None
    available_for_existing_patients: Optional[bool] = None
    available_telehealth: Optional[bool] = None
    requires_referral: Optional[bool] = None
    requires_authorization: Optional[bool] = None
    same_day_allowed: Optional[bool] = None
    advance_booking_days_max: Optional[int] = None
    patient_instructions: Optional[str] = None
    pre_visit_forms: Optional[list[str]] = None
    default_cpt_codes: Optional[list[str]] = None
    display_order: Optional[int] = None
    color: Optional[str] = None
    metadata: Optional[dict] = None
    is_active: Optional[bool] = None


class VisitTypeRead(VisitTypeBase, TimestampMixin):
    id: UUID
