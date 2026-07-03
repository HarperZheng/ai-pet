from __future__ import annotations

from datetime import date

from ai_pet_agent.config.settings import PROACTIVE_CONFIG
from ai_pet_agent.storage.database import Database
from ai_pet_agent.storage.models import AppSettings


class ProactiveManager:
    def __init__(self, db: Database) -> None:
        self.db = db

    def can_send(self, settings: AppSettings) -> bool:
        if not settings.proactive_enabled or settings.notification_frequency == "off":
            return False
        today = date.today().isoformat()
        sent_key = f"proactive_sent:{today}"
        sent = int(self.db.get_state(sent_key, 0))
        cap = PROACTIVE_CONFIG["max_daily_messages"].get(settings.notification_frequency, 0)
        return sent < cap

    def record_sent(self) -> None:
        today = date.today().isoformat()
        sent_key = f"proactive_sent:{today}"
        self.db.set_state(sent_key, int(self.db.get_state(sent_key, 0)) + 1)
