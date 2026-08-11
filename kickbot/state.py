"""Thread-safe status registry for Kick Stream Monitor bots."""

from __future__ import annotations

import threading
from copy import deepcopy
from typing import Any


class StatusRegistry:
    """Thread-safe dict of bot statuses protected by a Lock."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._bots: dict[int, dict[str, Any]] = {}

    def update(self, bot_id: int, **kwargs: Any) -> None:
        with self._lock:
            if bot_id not in self._bots:
                self._bots[bot_id] = {
                    "id": bot_id,
                    "email": "",
                    "status": "queued",
                    "error": "",
                    "uptime_seconds": 0,
                    "started_at": None,
                }
            self._bots[bot_id].update(kwargs)
            # Truncate error messages to 120 chars
            err = self._bots[bot_id].get("error")
            if isinstance(err, str) and len(err) > 120:
                self._bots[bot_id]["error"] = err[:120]

    def snapshot(self) -> dict[int, dict[str, Any]]:
        with self._lock:
            return deepcopy(self._bots)

    def clear(self) -> None:
        with self._lock:
            self._bots.clear()


# Global shared registry
registry = StatusRegistry()
