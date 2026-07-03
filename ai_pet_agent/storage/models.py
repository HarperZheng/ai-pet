from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(slots=True)
class UserProfile:
    scene_tags: list[str] = field(default_factory=list)
    style_tags: list[str] = field(default_factory=list)
    interest_tags: list[str] = field(default_factory=list)
    reminder_preference: dict[str, str] = field(default_factory=dict)
    confidence: float = 0.0
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))


@dataclass(slots=True)
class Message:
    role: str
    content: str
    is_valid: bool = False
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))


@dataclass(slots=True)
class AppSettings:
    pet_position_x: int | None = None
    pet_position_y: int | None = None
    always_on_top: bool = True
    notification_frequency: str = "medium"
    quiet_hours_start: int = 22
    quiet_hours_end: int = 9
    auto_start: bool = False
    proactive_enabled: bool = True
    personalized_enabled: bool = True
