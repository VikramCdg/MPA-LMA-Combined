from __future__ import annotations

from typing import Optional
from uuid import UUID

from pydantic import Field, field_validator

from app.models.base import BusinessMode
from .common import BaseSchema, TimestampMixin, _normalize_phone


class PracticeBase(BaseSchema):
    name: str
    business_mode: BusinessMode = BusinessMode.healthcare
    domain_type: str = "medical_practice"

    phone: Optional[str] = None
    fax: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None

    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None
    country: str = "USA"
    timezone: str = "America/New_York"

    npi: Optional[str] = None
    tax_id: Optional[str] = None
    taxonomy_code: Optional[str] = None

    hours: dict = Field(default_factory=dict)
    logo_url: Optional[str] = None
    primary_color: Optional[str] = "#2563EB"
    settings: dict = Field(default_factory=dict)
    metadata: dict = Field(default_factory=dict)
    is_active: bool = True

    @field_validator("phone", "fax")
    @classmethod
    def normalize_phone(cls, v: Optional[str]) -> Optional[str]:
        return _normalize_phone(v)


class PracticeCreate(PracticeBase):
    pass


class PracticeUpdate(BaseSchema):
    name: Optional[str] = None
    business_mode: Optional[BusinessMode] = None
    phone: Optional[str] = None
    fax: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None
    country: Optional[str] = None
    timezone: Optional[str] = None
    hours: Optional[dict] = None
    logo_url: Optional[str] = None
    primary_color: Optional[str] = None
    settings: Optional[dict] = None
    metadata: Optional[dict] = None
    is_active: Optional[bool] = None


class PracticeRead(PracticeBase, TimestampMixin):
    id: UUID


class FAQBase(BaseSchema):
    question: str
    answer: str
    keywords: list[str] = Field(default_factory=list)
    category: Optional[str] = None
    display_order: int = 0
    is_active: bool = True


class FAQCreate(FAQBase):
    practice_id: UUID


class FAQUpdate(BaseSchema):
    question: Optional[str] = None
    answer: Optional[str] = None
    keywords: Optional[list[str]] = None
    category: Optional[str] = None
    display_order: Optional[int] = None
    is_active: Optional[bool] = None


class FAQRead(FAQBase, TimestampMixin):
    id: UUID
    practice_id: UUID
