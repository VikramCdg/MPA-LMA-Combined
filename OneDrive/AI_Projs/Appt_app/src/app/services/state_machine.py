from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional
from uuid import UUID

from app.services.flow_loader import FlowLoader
from app.services.handlers import (
    ChoiceHandler,
    EndHandler,
    HandoffHandler,
    InputHandler,
    SlotPickerHandler,
    SystemHandler,
)
from app.services.session import SessionData, SessionManager


@dataclass
class StateResponse:
    session_id: UUID
    state_id: str
    state_type: str
    message: str
    options: Optional[list[dict]] = None
    fields: Optional[list[dict]] = None
    slots: Optional[list[dict]] = None
    is_terminal: bool = False
    handoff_queue: Optional[str] = None
    collected_data: Optional[dict] = None


class StateMachine:
    """
    Conversation state machine orchestrator.
    """

    def __init__(self, flow_path: str | Path):
        self.flow = FlowLoader.load(flow_path)
        self.states: Dict[str, dict] = self.flow.get("states", {})
        self.handlers = {
            "choice": ChoiceHandler(),
            "input": InputHandler(),
            "system": SystemHandler(),
            "slot_picker": SlotPickerHandler(),
            "handoff": HandoffHandler(),
            "end": EndHandler(),
        }
        self.session_manager = SessionManager()
        self.start_state = self.flow.get("start_state") or next(iter(self.states))

    async def start_session(self, practice_id: UUID, channel: str = "chat") -> StateResponse:
        """
        Initialize a new conversation session at the configured start state.
        """
        session = await self.session_manager.create(
            practice_id=practice_id, channel=channel, current_state=self.start_state
        )
        return await self._build_response(session, self.start_state)

    async def process_input(self, session_id: UUID, user_input: str) -> StateResponse:
        session = await self.session_manager.get(session_id)
        if not session:
            raise ValueError("Session not found")

        state_config = self._get_state_config(session.current_state)
        handler = self._get_handler(state_config)
        next_state, data_to_store = await handler.process(state_config, session, user_input)

        if data_to_store:
            for key, value in data_to_store.items():
                session = await self.session_manager.store_data(session_id, key, value)

        # transition
        target_state = next_state or state_config.get("next")
        if target_state:
            session = await self.session_manager.add_to_history(session_id, target_state)
            return await self._build_response(session, target_state)

        # no next -> terminal
        return StateResponse(
            session_id=session.session_id,
            state_id=session.current_state or "",
            state_type=state_config.get("type", ""),
            message=state_config.get("message", ""),
            is_terminal=True,
            collected_data=session.collected_data,
        )

    async def get_session(self, session_id: UUID) -> SessionData | None:
        return await self.session_manager.get(session_id)

    def _get_state_config(self, state_id: Optional[str]) -> dict:
        if not state_id or state_id not in self.states:
            raise ValueError(f"Unknown state: {state_id}")
        return self.states[state_id]

    def _get_handler(self, state_config: dict):
        state_type = state_config.get("type")
        handler = self.handlers.get(state_type)
        if not handler:
            raise ValueError(f"No handler for state type: {state_type}")
        return handler

    async def _build_response(self, session: SessionData, state_id: str) -> StateResponse:
        config = self._get_state_config(state_id)
        handler = self._get_handler(config)
        partial = await handler.enter(config, session)
        return StateResponse(
            session_id=session.session_id,
            state_id=state_id,
            state_type=partial.get("state_type", config.get("type", "")),
            message=partial.get("message", ""),
            options=partial.get("options"),
            fields=partial.get("fields"),
            slots=partial.get("slots"),
            is_terminal=partial.get("is_terminal", False),
            handoff_queue=partial.get("handoff_queue"),
            collected_data=session.collected_data,
        )
