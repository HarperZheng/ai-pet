from __future__ import annotations

import re

from ai_pet_agent.storage.database import Database
from ai_pet_agent.storage.models import Message


class ConversationManager:
    def __init__(self, db: Database) -> None:
        self.db = db
        self.messages = db.list_messages()
        self.round_count = int(db.get_state("round_count", 0))

    def is_valid_user_message(self, content: str) -> bool:
        return bool(content.strip())
        # compact = re.sub(r"\s+", "", content)
        # if len(compact) < 2:
        #     return False
        # return not bool(re.fullmatch(r"(.)\1{2,}", compact))

    def add_user_message(self, content: str) -> Message:
        message = Message("user", content.strip(), self.is_valid_user_message(content))
        self.messages.append(message)
        self.db.save_message(message)
        return message

    def add_assistant_message(self, content: str, paired_user_valid: bool) -> Message:
        message = Message("assistant", content.strip(), False)
        self.messages.append(message)
        self.db.save_message(message)

        print(
            "paired_user_valid =",
            paired_user_valid,
            "round=",
            self.round_count,
        )
        if paired_user_valid:
            self.round_count += 1
            self.db.set_state("round_count", self.round_count)
        return message

    def clear(self) -> None:
        self.messages.clear()
        self.round_count = 0
        self.db.clear_messages()
        self.db.set_state("round_count", 0)

    def recent_user_text(self, limit: int = 8) -> str:
        return "\n".join(m.content for m in self.messages if m.role == "user")[-1000:]
