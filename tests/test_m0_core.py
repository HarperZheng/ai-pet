from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ai_pet_agent.core.ai_client import MockAIClient
from ai_pet_agent.core.app import AppController
from ai_pet_agent.core.conversation_manager import ConversationManager
from ai_pet_agent.core.profile_manager import ProfileManager
from ai_pet_agent.core.proactive_manager import ProactiveManager
from ai_pet_agent.analytics.tracker import EventTracker
from ai_pet_agent.storage.database import Database


class M0CoreTests(unittest.TestCase):
    def make_db(self) -> Database:
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        return Database(Path(tmp.name) / "test.sqlite3")

    def test_valid_round_count_requires_meaningful_user_message_and_ai_reply(self) -> None:
        db = self.make_db()
        manager = ConversationManager(db)

        empty = manager.add_user_message(" ")
        manager.add_assistant_message("你好", empty.is_valid)
        repeated = manager.add_user_message("aaaa")
        manager.add_assistant_message("换个说法试试", repeated.is_valid)
        valid = manager.add_user_message("帮我规划今天的任务")
        manager.add_assistant_message("可以", valid.is_valid)

        self.assertEqual(manager.round_count, 1)

    def test_profile_generation_extracts_m0_tags(self) -> None:
        db = self.make_db()
        profile = ProfileManager(db).generate_profile("我是产品经理，想用AI写文案和规划工作待办，回答简洁一点")

        self.assertIn("办公", profile.scene_tags)
        self.assertIn("写作", profile.scene_tags)
        self.assertIn("简洁", profile.style_tags)
        self.assertGreaterEqual(profile.confidence, 0.6)

    def test_mock_ai_handles_task_planning_and_safety(self) -> None:
        ai = MockAIClient()

        self.assertIn("三类", ai.send_message("帮我规划今天的待办", 0).text)
        self.assertIn("紧急危险", ai.send_message("我想伤害自己", 0).text)

    def test_proactive_frequency_cap(self) -> None:
        db = self.make_db()
        settings = db.load_settings()
        settings.notification_frequency = "low"
        manager = ProactiveManager(db)

        self.assertTrue(manager.can_send(settings))
        manager.record_sent()
        self.assertFalse(manager.can_send(settings))

    def test_reset_all_returns_to_round_zero_and_unhatched_state(self) -> None:
        db = self.make_db()
        tracker = EventTracker(db.path.parent / "events.jsonl")
        controller = AppController(db=db, tracker=tracker)

        for index in range(6):
            controller.send_user_message(f"帮我规划第{index}个任务")

        self.assertEqual(controller.round_count, 6)
        self.assertTrue(controller.is_hatched)
        self.assertIsNotNone(controller.profile_manager.get_profile())

        controller.reset_all()

        self.assertEqual(controller.round_count, 0)
        self.assertFalse(controller.is_hatched)
        self.assertEqual(controller.conversation.messages, [])
        self.assertIsNone(controller.profile_manager.get_profile())


if __name__ == "__main__":
    unittest.main()
