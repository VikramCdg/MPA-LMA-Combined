from __future__ import annotations

import re
from abc import ABC, abstractmethod
from typing import Any, Tuple

from app.services.session import SessionData


class BaseStateHandler(ABC):
    @abstractmethod
    async def enter(self, state_config: dict, session: SessionData) -> dict:
        """
        Called when entering this state. Should return a partial StateResponse payload.
        """

    @abstractmethod
    async def process(
        self, state_config: dict, session: SessionData, user_input: str
    ) -> Tuple[str | None, dict[str, Any]]:
        """
        Process user input for this state, returning (next_state_id, data_to_store).
        """

    def validate_input(self, value: str, validation: str | None) -> bool:
        """
        Minimal validation helpers by type.
        """

        if not validation:
            return True
        if validation == "text":
            return bool(value.strip())
        if validation == "name":
            return bool(re.fullmatch(r"[A-Za-z\\-\\s']+", value))
        if validation == "phone":
            return bool(re.fullmatch(r"[+()\\d\\s-]{7,20}", value))
        if validation == "email":
            return bool(re.fullmatch(r"[^@\\s]+@[^@\\s]+\\.[^@\\s]+", value))
        if validation == "date":
            return bool(re.fullmatch(r"(\\d{4}-\\d{2}-\\d{2})|(\\d{2}/\\d{2}/\\d{4})", value))
        if validation == "zip":
            return bool(re.fullmatch(r"\\d{5}(?:-\\d{4})?", value))
        return True
