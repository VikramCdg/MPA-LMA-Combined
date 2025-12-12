from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict


class FlowLoader:
    """
    Small utility to load JSON-based conversation flows.
    """

    @staticmethod
    def load(flow_path: str | Path) -> Dict[str, Any]:
        path = Path(flow_path)
        if not path.exists():
            raise FileNotFoundError(f"Flow file not found: {path}")
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
