from __future__ import annotations

from typing import Any, Tuple

from app.services.session import SessionData
from .base import BaseStateHandler


class ChoiceHandler(BaseStateHandler):
    async def enter(self, state_config: dict, session: SessionData) -> dict:
        return {
            "message": state_config.get("message", ""),
            "options": state_config.get("options", []),
            "state_type": "choice",
        }

    async def process(
        self, state_config: dict, session: SessionData, user_input: str
    ) -> Tuple[str | None, dict[str, Any]]:
        normalized = user_input.strip()
        next_map = state_config.get("next", {})
        # Allow matching by option value or label (case-insensitive)
        target = next_map.get(normalized)
        if not target:
            for opt in state_config.get("options", []):
                if opt.get("label", "").lower() == normalized.lower():
                    target = next_map.get(opt.get("value")) or next_map.get(opt.get("label"))
                    break
        if not target:
            # fallback: if only one default next
            target = state_config.get("next")
        return target, {}
