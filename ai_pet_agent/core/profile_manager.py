from __future__ import annotations

from datetime import datetime

from ai_pet_agent.config.pet_templates import PET_TEMPLATES
from ai_pet_agent.storage.database import Database
from ai_pet_agent.storage.models import UserProfile


class ProfileManager:
    SCENE_KEYWORDS = {
        "办公": ["办公", "工作", "会议", "待办", "计划", "总结", "邮件"],
        "学习": ["学习", "复习", "考试", "课程", "入门"],
        "写作": ["写", "文案", "文章", "朋友圈", "脚本"],
        "编程": ["代码", "编程", "bug", "程序", "开发"],
        "情绪陪伴": ["累", "烦", "难过", "压力", "陪我"],
    }
    STYLE_KEYWORDS = {
        "简洁": ["简单", "简洁", "短一点"],
        "鼓励": ["鼓励", "加油", "害怕", "不会"],
        "严谨": ["严谨", "结构", "框架"],
        "温柔": ["温柔", "陪", "慢慢"],
    }
    INTEREST_KEYWORDS = {
        "科技": ["AI", "科技", "工具"],
        "猫": ["猫", "宠物", "可爱"],
        "动漫": ["动漫", "二次元"],
        "阅读": ["书", "阅读"],
    }

    def __init__(self, db: Database) -> None:
        self.db = db

    def get_profile(self) -> UserProfile | None:
        return self.db.load_profile()

    def generate_profile(self, text: str) -> UserProfile:
        profile = UserProfile(
            scene_tags=self._match(self.SCENE_KEYWORDS, text) or ["办公"],
            style_tags=self._match(self.STYLE_KEYWORDS, text) or ["鼓励", "温柔"],
            interest_tags=self._match(self.INTEREST_KEYWORDS, text) or ["猫", "科技"],
            reminder_preference={"frequency": "medium", "window": "09:00-22:00"},
            confidence=0.72,
            updated_at=datetime.now().isoformat(timespec="seconds"),
        )
        self.db.save_profile(profile)
        return profile

    def delete_profile(self) -> None:
        self.db.delete_profile()

    def match_pet_template(self, profile: UserProfile) -> dict:
        return PET_TEMPLATES[0]

    def _match(self, mapping: dict[str, list[str]], text: str) -> list[str]:
        lower = text.lower()
        return [tag for tag, words in mapping.items() if any(word.lower() in lower for word in words)]
