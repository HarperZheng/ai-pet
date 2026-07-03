from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from ai_pet_agent.config.settings import APP_VERSION, EVENT_LOG_PATH


class EventTracker:
    def __init__(self, path: Path = EVENT_LOG_PATH) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def track(self, event: str, **properties: Any) -> None:
        payload = {
            "event": event,
            "version": APP_VERSION,
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "properties": properties,
        }
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(payload, ensure_ascii=False) + "\n")

    def summary(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        if not self.path.exists():
            return counts
        with self.path.open("r", encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                event = json.loads(line)["event"]
                counts[event] = counts.get(event, 0) + 1
        return counts
