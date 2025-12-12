from __future__ import annotations

from typing import Any, Tuple

from app.services.session import SessionData
from .base import BaseStateHandler


class HandoffHandler(BaseStateHandler):
    async def enter(self, state_config: dict, session: SessionData) -> dict:
        return {
            "message": state_config.get("message", "Transferring you to a staff member."),
            "handoff_queue": state_config.get("queue"),
            "state_type": "handoff",
        }

    async def process(
        self, state_config: dict, session: SessionData, user_input: str | None
    ) -> Tuple[str | None, dict[str, Any]]:
        # Handoff is typically terminal or moves to a confirmation state
        return state_config.get("next"), {"handoff_queue": state_config.get("queue")}
