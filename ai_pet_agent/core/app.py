from __future__ import annotations

from ai_pet_agent.analytics import events
from ai_pet_agent.analytics.tracker import EventTracker
from ai_pet_agent.config.settings import HATCH_CONFIG
from ai_pet_agent.core.ai_client import MockAIClient, KimiAIClient
from ai_pet_agent.core.conversation_manager import ConversationManager
from ai_pet_agent.core.profile_manager import ProfileManager
from ai_pet_agent.core.proactive_manager import ProactiveManager
from ai_pet_agent.storage.database import Database


class AppController:
    def __init__(self, db: Database | None = None, tracker: EventTracker | None = None) -> None:
        self.db = db or Database()
        self.tracker = tracker or EventTracker()
        self.conversation = ConversationManager(self.db)
        self.profile_manager = ProfileManager(self.db)
        self.proactive = ProactiveManager(self.db)
        self.ai = KimiAIClient()
        self.settings = self.db.load_settings()
        self.is_hatched = bool(self.db.get_state("is_hatched", False))
        self.tracker.track(events.APP_FIRST_OPEN)

    @property
    def round_count(self) -> int:
        return self.conversation.round_count

    def current_egg_stage(self) -> dict:
        stages = HATCH_CONFIG["egg_stages"]
        index = min(self.round_count, len(stages) - 1)
        return stages[index]

    def send_user_message(self, content: str) -> tuple[str, bool]:
        user_msg = self.conversation.add_user_message(content)
        self.tracker.track(
            events.CHAT_MESSAGE_SENT,
            valid=user_msg.is_valid,
            round_bucket=min(self.round_count, HATCH_CONFIG["required_rounds"]),
        )
        response = self.ai.send_message(content, self.round_count) 
        self.conversation.add_assistant_message(response.text, user_msg.is_valid and response.ok)
        self.tracker.track(events.CHAT_RESPONSE_SUCCESS, ok=response.ok)
        hatched_now = self.maybe_hatch()
        return response.text, hatched_now

    def maybe_hatch(self) -> bool:
        if self.is_hatched or self.round_count < HATCH_CONFIG["required_rounds"]:
            return False
        profile = self.profile_manager.generate_profile(self.conversation.recent_user_text())
        pet = self.profile_manager.match_pet_template(profile)
        self.is_hatched = True
        self.db.set_state("is_hatched", True)
        self.tracker.track(
            events.PET_HATCHED,
            pet_type=pet["id"],
            scene_tags=profile.scene_tags,
            confidence=profile.confidence,
        )
        return True

    def proactive_message(self) -> str | None:
        if not self.proactive.can_send(self.settings):
            return None
        profile = self.profile_manager.get_profile()
        tags = [] if profile is None else profile.scene_tags
        message = self.ai.generate_proactive_message(tags)
        self.proactive.record_sent()
        self.tracker.track(events.PROACTIVE_MESSAGE_SENT, frequency=self.settings.notification_frequency)
        return message

    def save_settings(self) -> None:
        self.db.save_settings(self.settings)

    def reset_profile(self) -> None:
        self.profile_manager.delete_profile()
        self.is_hatched = False
        self.db.set_state("is_hatched", False)
        self.tracker.track(events.PROFILE_DELETED)

    def reset_all(self) -> None:
        self.reset_profile()
        self.conversation.clear()


class PetAgentApp:
    def run(self, argv: list[str]) -> int:
        try:
            from ai_pet_agent.ui.qt_app import run_qt_app
        except ModuleNotFoundError as exc:
            if exc.name in {"PySide6", "shiboken6"}:
                print("PySide6 is not installed. Install dependencies with: pip install -r requirements.txt")
                return 2
            raise
        return run_qt_app(argv, AppController())
