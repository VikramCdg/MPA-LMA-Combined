from __future__ import annotations

from typing import Any, Tuple

from app.services.session import SessionData
from .base import BaseStateHandler


class InputHandler(BaseStateHandler):
    async def enter(self, state_config: dict, session: SessionData) -> dict:
        return {
            "message": state_config.get("message", ""),
            "fields": state_config.get("fields", []),
            "state_type": "input",
        }

    async def process(
        self, state_config: dict, session: SessionData, user_input: str
    ) -> Tuple[str | None, dict[str, Any]]:
        fields = state_config.get("fields", [])
        # For simplicity, map single-field inputs directly; multi-field parsing omitted
        data_to_store: dict[str, Any] = {}
        next_state = state_config.get("next")

        if fields:
            field = fields[0]
            name = field.get("name") or "value"
            validation = field.get("validation")
            required = field.get("required", False)
            if required and not user_input.strip():
                raise ValueError("Input required")
            if not self.validate_input(user_input, validation):
                raise ValueError("Invalid input")
            data_to_store[name] = user_input.strip()

        return next_state, data_to_store
