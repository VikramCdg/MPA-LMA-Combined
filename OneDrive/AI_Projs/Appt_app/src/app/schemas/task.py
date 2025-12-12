from __future__ import annotations

from datetime import date, datetime, time
from typing import Optional
from uuid import UUID

from pydantic import Field

from .common import BaseSchema, TimestampMixin


class TaskBase(BaseSchema):
    practice_id: UUID
    lead_id: Optional[UUID] = None
    patient_id: Optional[UUID] = None
    appointment_id: Optional[UUID] = None
    task_type: str
    title: str
    description: Optional[str] = None
    assigned_to: Optional[UUID] = None
    due_date: Optional[date] = None
    due_time: Optional[time] = None
    due_datetime: Optional[datetime] = None
    status: str = "pending"
    completed_at: Optional[datetime] = None
    completed_by: Optional[UUID] = None
    priority: str = "normal"
    auto_generated: bool = False
    trigger_event: Optional[str] = None
    metadata: dict = Field(default_factory=dict)
    is_deleted: bool = False
    created_by: Optional[UUID] = None


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseSchema):
    title: Optional[str] = None
    description: Optional[str] = None
    assigned_to: Optional[UUID] = None
    due_date: Optional[date] = None
    due_time: Optional[time] = None
    due_datetime: Optional[datetime] = None
    status: Optional[str] = None
    completed_at: Optional[datetime] = None
    completed_by: Optional[UUID] = None
    priority: Optional[str] = None
    metadata: Optional[dict] = None
    is_deleted: Optional[bool] = None


class TaskRead(TaskBase, TimestampMixin):
    id: UUID
