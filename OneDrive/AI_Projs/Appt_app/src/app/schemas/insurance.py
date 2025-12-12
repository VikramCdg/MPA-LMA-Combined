from __future__ import annotations

from typing import Optional
from uuid import UUID

from pydantic import Field

from .common import BaseSchema, TimestampMixin


class InsuranceCarrierBase(BaseSchema):
    practice_id: UUID
    name: str
    aliases: list[str] = Field(default_factory=list)
    is_accepted: bool = True
    accepted_plan_types: list[str] = Field(default_factory=list)
    rejected_plan_types: list[str] = Field(default_factory=list)
    payer_id: Optional[str] = None
    notes: Optional[str] = None
    metadata: dict = Field(default_factory=dict)
    is_active: bool = True


class InsuranceCarrierCreate(InsuranceCarrierBase):
    pass


class InsuranceCarrierUpdate(BaseSchema):
    name: Optional[str] = None
    aliases: Optional[list[str]] = None
    is_accepted: Optional[bool] = None
    accepted_plan_types: Optional[list[str]] = None
    rejected_plan_types: Optional[list[str]] = None
    payer_id: Optional[str] = None
    notes: Optional[str] = None
    metadata: Optional[dict] = None
    is_active: Optional[bool] = None


class InsuranceCarrierRead(InsuranceCarrierBase, TimestampMixin):
    id: UUID
