from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import Field

from .common import BaseSchema


class CommunicationLogBase(BaseSchema):
    practice_id: UUID
    patient_id: Optional[UUID] = None
    lead_id: Optional[UUID] = None
    appointment_id: Optional[UUID] = None
    direction: str
    channel: str
    from_address: Optional[str] = None
    to_address: Optional[str] = None
    subject: Optional[str] = None
    content: Optional[str] = None
    content_type: Optional[str] = None
    call_duration_seconds: Optional[int] = None
    call_recording_url: Optional[str] = None
    call_transcript: Optional[str] = None
    voicemail: bool = False
    status: Optional[str] = None
    status_detail: Optional[str] = None
    template_id: Optional[str] = None
    automation_trigger: Optional[str] = None
    external_message_id: Optional[str] = None
    metadata: dict = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: Optional[UUID] = None


class CommunicationLogCreate(CommunicationLogBase):
    pass


class CommunicationLogUpdate(BaseSchema):
    status: Optional[str] = None
    status_detail: Optional[str] = None
    call_transcript: Optional[str] = None
    voicemail: Optional[bool] = None
    metadata: Optional[dict] = None


class CommunicationLogRead(CommunicationLogBase):
    id: UUID
