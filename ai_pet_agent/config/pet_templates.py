from __future__ import annotations

PET_TEMPLATES = [
    {
        "id": "pixel_cat",
        "name": "像素猫",
        "nickname": "阿绵",
        "description": "一只温柔机灵的像素猫，会眨眼、摇尾巴，也会提醒你休息。",
        "animation_paths": {
            "blink": "cats/blink",
            "tail": "cats/tail",
            "walk": "cats/walk",
        },
        "matching_tags": {
            "scene": ["学习", "办公", "写作", "编程", "情绪陪伴", "娱乐"],
            "style": ["可爱", "温柔", "鼓励", "简洁"],
            "interest": ["猫", "像素", "科技", "萌系"],
        },
        "personality": {"tone": "gentle", "emoji": "🐱"},
        "default_animation": "walk",
        "frame_rates": {"blink": 10, "tail": 12, "walk": 8},
    }
]
