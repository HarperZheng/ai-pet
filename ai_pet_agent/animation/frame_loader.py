from __future__ import annotations

from pathlib import Path

from ai_pet_agent.config.settings import ASSET_ROOT


def asset_path(relative_path: str) -> Path:
    return ASSET_ROOT / relative_path


def list_frames(relative_dir: str) -> list[Path]:
    directory = asset_path(relative_dir)
    return sorted(directory.glob("*.png"))
