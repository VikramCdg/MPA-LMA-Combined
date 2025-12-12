from __future__ import annotations

from typing import Any, Tuple

from app.services.session import SessionData
from .base import BaseStateHandler


class EndHandler(BaseStateHandler):
    async def enter(self, state_config: dict, session: SessionData) -> dict:
        return {
            "message": state_config.get("message", "Thanks! We're all set."),
            "state_type": "end",
            "is_terminal": True,
        }

    async def process(
        self, state_config: dict, session: SessionData, user_input: str | None
    ) -> Tuple[str | None, dict[str, Any]]:
        return None, {}
