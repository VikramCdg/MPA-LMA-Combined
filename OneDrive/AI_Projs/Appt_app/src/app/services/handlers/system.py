from __future__ import annotations

from typing import Any, Tuple

from app.services.session import SessionData
from .base import BaseStateHandler


class SystemHandler(BaseStateHandler):
    async def enter(self, state_config: dict, session: SessionData) -> dict:
        return {"message": state_config.get("message", ""), "state_type": "system"}

    async def process(
        self, state_config: dict, session: SessionData, user_input: str | None
    ) -> Tuple[str | None, dict[str, Any]]:
        action = state_config.get("action")
        next_map = state_config.get("next", {})

        outcome = await self._run_action(action, session)
        next_state = None
        if isinstance(next_map, dict):
            next_state = next_map.get(outcome) or next_map.get("default")
        else:
            next_state = state_config.get("next")

        return next_state, {"system_action": action, "outcome": outcome}

    async def _run_action(self, action: str | None, session: SessionData) -> str:
        # Placeholder logic; extend with real integrations
        if action == "check_insurance_fit":
            return "accepted"
        if action == "lookup_patient":
            return "found"
        if action == "check_availability":
            return "available"
        if action == "create_lead":
            return "created"
        if action == "create_appointment":
            return "created"
        return "default"
