from __future__ import annotations

from typing import Optional
from uuid import UUID

from pydantic import Field, field_validator

from .common import BaseSchema, TimestampMixin, _normalize_phone


class StaffBase(BaseSchema):
    practice_id: UUID
    first_name: str
    last_name: str
    email: str
    phone: Optional[str] = None
    password_hash: Optional[str] = None
    role: str = "receptionist"
    permissions: dict = Field(default_factory=dict)
    is_active: bool = True
    last_login: Optional[str] = None
    metadata: dict = Field(default_factory=dict)

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, v: Optional[str]) -> Optional[str]:
        return _normalize_phone(v)


class StaffCreate(StaffBase):
    pass


class StaffUpdate(BaseSchema):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    password_hash: Optional[str] = None
    role: Optional[str] = None
    permissions: Optional[dict] = None
    is_active: Optional[bool] = None
    metadata: Optional[dict] = None


class StaffRead(StaffBase, TimestampMixin):
    id: UUID
