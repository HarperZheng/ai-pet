from __future__ import annotations

from pathlib import Path

APP_NAME = "AI Pet Agent"
APP_VERSION = "0.1.0"

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ASSET_ROOT = PROJECT_ROOT
DATA_DIR = PROJECT_ROOT / ".local_data"
DATABASE_PATH = DATA_DIR / "ai_pet_agent.sqlite3"
EVENT_LOG_PATH = DATA_DIR / "events.jsonl"

WINDOW_CONFIG = {
    "pet_width": 150,
    "pet_height": 170,
    "chat_bubble_width": 380,
    "chat_bubble_height": 500,
    "settings_width": 560,
    "settings_height": 420,
    "animation_fps": 10,
}

AI_CONFIG = {
    "mock_mode": False,
    "base_url": "https://api.moonshot.cn/v1/chat/completions",
    "api_key": "sk-xxxxxx",
    "model": "moonshot-v1-8k",
    "timeout": 30,
    "max_retries": 3,
}

HATCH_CONFIG = {
    "required_rounds": 6,
    "min_profile_confidence": 0.6,
    "animation_duration_ms": 3600,
    "egg_stages": [
        {"rounds": 0, "image": "eggs/1.png", "description": "初始蛋"},
        {"rounds": 1, "image": "eggs/1.png", "description": "微光蛋"},
        {"rounds": 2, "image": "eggs/2.png", "description": "摇动蛋"},
        {"rounds": 3, "image": "eggs/2.png", "description": "裂纹蛋"},
        {"rounds": 4, "image": "eggs/3.png", "description": "待孵化蛋"},
        {"rounds": 5, "image": "eggs/3.png", "description": "即将孵化"},
    ],
}

PROACTIVE_CONFIG = {
    "default_frequency": "medium",
    "max_daily_messages": {"high": 5, "medium": 2, "low": 1, "off": 0},
    "quiet_hours": {"start": 22, "end": 9},
}

SUGGESTED_PROMPTS = [
    "帮我规划今天的待办",
    "给我推荐3个AI入门问题",
    "帮我写一段朋友圈文案",
]
