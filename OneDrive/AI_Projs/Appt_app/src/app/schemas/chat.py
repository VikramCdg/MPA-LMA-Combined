from __future__ import annotations

from typing import Optional
from uuid import UUID

from .common import BaseSchema


class ChatStartRequest(BaseSchema):
    practice_id: UUID
    channel: str = "chat"


class ChatStartResponse(BaseSchema):
    session_id: str
    state: str
    message: str
    options: Optional[list[dict]] = None
    input_fields: Optional[list[dict]] = None


class ChatMessageRequest(BaseSchema):
    session_id: str
    user_input: str


class ChatMessageResponse(BaseSchema):
    state: str
    message: str
    state_type: Optional[str] = None
    options: Optional[list[dict]] = None
    input_fields: Optional[list[dict]] = None
    slots: Optional[list[dict]] = None
    is_terminal: bool = False
    handoff_queue: Optional[str] = None
