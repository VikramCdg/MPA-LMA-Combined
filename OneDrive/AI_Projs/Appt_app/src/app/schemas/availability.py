from __future__ import annotations

from datetime import date, time
from typing import Optional
from uuid import UUID

from pydantic import Field

from .common import BaseSchema, TimestampMixin


class AvailabilityTemplateBase(BaseSchema):
    practice_id: UUID
    provider_id: UUID
    day_of_week: int
    start_time: time
    end_time: time
    location_type: str = "in_person"
    location_name: Optional[str] = None
    visit_types_allowed: list[str] = Field(default_factory=list)
    new_patients_allowed: bool = True
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    is_active: bool = True


class AvailabilityTemplateCreate(AvailabilityTemplateBase):
    pass


class AvailabilityTemplateUpdate(BaseSchema):
    day_of_week: Optional[int] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    location_type: Optional[str] = None
    location_name: Optional[str] = None
    visit_types_allowed: Optional[list[str]] = None
    new_patients_allowed: Optional[bool] = None
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    is_active: Optional[bool] = None


class AvailabilityTemplateRead(AvailabilityTemplateBase, TimestampMixin):
    id: UUID


class AvailabilityOverrideBase(BaseSchema):
    practice_id: UUID
    provider_id: Optional[UUID] = None
    override_date: date
    override_type: str
    is_full_day_block: bool = False
    block_start_time: Optional[time] = None
    block_end_time: Optional[time] = None
    block_reason: Optional[str] = None
    add_start_time: Optional[time] = None
    add_end_time: Optional[time] = None


class AvailabilityOverrideCreate(AvailabilityOverrideBase):
    pass


class AvailabilityOverrideUpdate(BaseSchema):
    override_type: Optional[str] = None
    is_full_day_block: Optional[bool] = None
    block_start_time: Optional[time] = None
    block_end_time: Optional[time] = None
    block_reason: Optional[str] = None
    add_start_time: Optional[time] = None
    add_end_time: Optional[time] = None


class AvailabilityOverrideRead(AvailabilityOverrideBase, TimestampMixin):
    id: UUID
