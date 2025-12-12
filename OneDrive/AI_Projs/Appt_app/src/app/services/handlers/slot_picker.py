from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Tuple

from app.services.session import SessionData
from .base import BaseStateHandler


class SlotPickerHandler(BaseStateHandler):
    async def enter(self, state_config: dict, session: SessionData) -> dict:
        days_ahead = state_config.get("config", {}).get("days_ahead", 7)
        slot_duration = state_config.get("config", {}).get("slot_duration", 30)
        slots = self._generate_slots(days_ahead, slot_duration)
        return {
            "message": state_config.get("message", ""),
            "slots": slots,
            "state_type": "slot_picker",
        }

    async def process(
        self, state_config: dict, session: SessionData, user_input: str
    ) -> Tuple[str | None, dict[str, Any]]:
        next_state = state_config.get("next")
        return next_state, {"selected_slot": user_input}

    def _generate_slots(self, days_ahead: int, slot_duration: int) -> list[dict[str, Any]]:
        now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
        slots: list[dict[str, Any]] = []
        for day in range(1, min(days_ahead, 14) + 1):
            base = now + timedelta(days=day)
            for hour in (9, 11, 14, 16):
                start = base.replace(hour=hour)
                end = start + timedelta(minutes=slot_duration)
                slots.append({"start": start.isoformat(), "end": end.isoformat()})
        return slots
