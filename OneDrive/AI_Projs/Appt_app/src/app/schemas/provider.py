from __future__ import annotations

from typing import Optional
from uuid import UUID

from pydantic import Field, field_validator

from .common import BaseSchema, TimestampMixin, _normalize_phone


class ProviderBase(BaseSchema):
    practice_id: UUID
    first_name: str
    last_name: str
    middle_name: Optional[str] = None
    display_name: Optional[str] = None
    credentials: Optional[str] = None
    title: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

    npi: Optional[str] = None
    dea_number: Optional[str] = None
    state_license: Optional[str] = None
    license_state: Optional[str] = None
    taxonomy_code: Optional[str] = None

    specialties: list[str] = Field(default_factory=list)
    default_slot_duration: int = 30
    max_patients_per_day: Optional[int] = None
    accepts_new_patients: bool = True
    visit_types: list[str] = Field(default_factory=list)

    photo_url: Optional[str] = None
    metadata: dict = Field(default_factory=dict)
    ehr_provider_id: Optional[str] = None
    ehr_system: Optional[str] = None
    is_active: bool = True
    is_deleted: bool = False

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, v: Optional[str]) -> Optional[str]:
        return _normalize_phone(v)


class ProviderCreate(ProviderBase):
    pass


class ProviderUpdate(BaseSchema):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    middle_name: Optional[str] = None
    display_name: Optional[str] = None
    credentials: Optional[str] = None
    title: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    npi: Optional[str] = None
    specialties: Optional[list[str]] = None
    default_slot_duration: Optional[int] = None
    max_patients_per_day: Optional[int] = None
    accepts_new_patients: Optional[bool] = None
    visit_types: Optional[list[str]] = None
    photo_url: Optional[str] = None
    metadata: Optional[dict] = None
    is_active: Optional[bool] = None
    is_deleted: Optional[bool] = None


class ProviderRead(ProviderBase, TimestampMixin):
    id: UUID
