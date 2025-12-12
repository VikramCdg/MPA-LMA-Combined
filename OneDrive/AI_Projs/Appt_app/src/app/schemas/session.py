from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import Field

from .common import BaseSchema


class ConversationSessionBase(BaseSchema):
    practice_id: UUID
    session_token: Optional[str] = None
    channel: str = "chat"
    current_state: Optional[str] = None
    state_history: list[dict] = Field(default_factory=list)
    collected_data: dict = Field(default_factory=dict)
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    otp_code: Optional[str] = None
    otp_sent_at: Optional[datetime] = None
    otp_attempts: int = 0
    otp_verified: bool = False
    outcome: Optional[str] = None
    lead_id: Optional[UUID] = None
    appointment_id: Optional[UUID] = None
    started_at: datetime = Field(default_factory=datetime.utcnow)
    last_activity_at: datetime = Field(default_factory=datetime.utcnow)
    ended_at: Optional[datetime] = None
    metadata: dict = Field(default_factory=dict)
    call_sid: Optional[str] = None
    caller_number: Optional[str] = None


class ConversationSessionCreate(ConversationSessionBase):
    pass


class ConversationSessionUpdate(BaseSchema):
    current_state: Optional[str] = None
    state_history: Optional[list[dict]] = None
    collected_data: Optional[dict] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    otp_code: Optional[str] = None
    otp_sent_at: Optional[datetime] = None
    otp_attempts: Optional[int] = None
    otp_verified: Optional[bool] = None
    outcome: Optional[str] = None
    lead_id: Optional[UUID] = None
    appointment_id: Optional[UUID] = None
    last_activity_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    metadata: Optional[dict] = None


class ConversationSessionRead(ConversationSessionBase):
    id: UUID
