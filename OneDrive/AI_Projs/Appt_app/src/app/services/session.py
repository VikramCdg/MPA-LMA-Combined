from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID, uuid4

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import AsyncSessionLocal
from app.models import ConversationSession


class SessionData:
    """
    Lightweight in-memory representation of a conversation session.
    """

    def __init__(
        self,
        session_id: UUID,
        practice_id: UUID,
        channel: str,
        current_state: Optional[str],
        state_history: list[str],
        collected_data: dict[str, Any],
    ):
        self.session_id = session_id
        self.practice_id = practice_id
        self.channel = channel
        self.current_state = current_state
        self.state_history = state_history
        self.collected_data = collected_data


class SessionManager:
    """
    Handles persistence of conversation sessions.
    """

    def __init__(self, session_factory: AsyncSessionLocal = AsyncSessionLocal):
        self.session_factory = session_factory

    async def create(self, practice_id: UUID, channel: str, current_state: str) -> SessionData:
        async with self.session_factory() as db:
            now = datetime.now(timezone.utc)
            conversation = ConversationSession(
                practice_id=practice_id,
                channel=channel,
                session_token=str(uuid4()),
                current_state=current_state,
                state_history=[current_state],
                collected_data={},
                started_at=now,
                last_activity_at=now,
            )
            db.add(conversation)
            await db.commit()
            await db.refresh(conversation)
            return self._to_data(conversation)

    async def get(self, session_id: UUID) -> Optional[SessionData]:
        async with self.session_factory() as db:
            result = await db.execute(
                select(ConversationSession).where(ConversationSession.id == session_id)
            )
            conversation = result.scalars().first()
            return self._to_data(conversation) if conversation else None

    async def update(self, session_id: UUID, **kwargs) -> SessionData:
        async with self.session_factory() as db:
            now = datetime.now(timezone.utc)
            kwargs.setdefault("last_activity_at", now)
            await db.execute(
                update(ConversationSession)
                .where(ConversationSession.id == session_id)
                .values(**kwargs)
            )
            await db.commit()
            return await self._get_fresh(db, session_id)

    async def add_to_history(self, session_id: UUID, state_id: str) -> SessionData:
        async with self.session_factory() as db:
            result = await db.execute(
                select(ConversationSession).where(ConversationSession.id == session_id)
            )
            conversation = result.scalars().first()
            if not conversation:
                raise ValueError("Session not found")
            conversation.state_history.append(state_id)
            conversation.current_state = state_id
            conversation.last_activity_at = datetime.now(timezone.utc)
            await db.commit()
            await db.refresh(conversation)
            return self._to_data(conversation)

    async def store_data(self, session_id: UUID, key: str, value: Any) -> SessionData:
        async with self.session_factory() as db:
            result = await db.execute(
                select(ConversationSession).where(ConversationSession.id == session_id)
            )
            conversation = result.scalars().first()
            if not conversation:
                raise ValueError("Session not found")
            conversation.collected_data[key] = value
            conversation.last_activity_at = datetime.now(timezone.utc)
            await db.commit()
            await db.refresh(conversation)
            return self._to_data(conversation)

    async def _get_fresh(self, db: AsyncSession, session_id: UUID) -> SessionData:
        result = await db.execute(
            select(ConversationSession).where(ConversationSession.id == session_id)
        )
        conversation = result.scalars().first()
        if not conversation:
            raise ValueError("Session not found")
        return self._to_data(conversation)

    def _to_data(self, conversation: ConversationSession) -> SessionData:
        return SessionData(
            session_id=conversation.id,
            practice_id=conversation.practice_id,
            channel=conversation.channel,
            current_state=conversation.current_state,
            state_history=list(conversation.state_history or []),
            collected_data=dict(conversation.collected_data or {}),
        )
