from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QPoint, QTimer, Qt, Signal
from PySide6.QtGui import QMouseEvent, QPixmap
from PySide6.QtWidgets import QLabel, QWidget

from ai_pet_agent.animation.frame_loader import asset_path, list_frames
from ai_pet_agent.config.settings import WINDOW_CONFIG
from ai_pet_agent.core.app import AppController


class PetWindow(QWidget):
    clicked = Signal()
    moved = Signal()

    def __init__(self, controller: AppController) -> None:
        super().__init__()
        self.controller = controller
        self.drag_offset: QPoint | None = None
        self.press_global: QPoint | None = None
        self.frames: list[Path] = []
        self.frame_index = 0
        self.label = QLabel(self)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setFixedSize(WINDOW_CONFIG["pet_width"], WINDOW_CONFIG["pet_height"])
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.refresh_window_flags()
        self.refresh_sprite()
        self._restore_position()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.next_frame)
        self.timer.start(1000 // WINDOW_CONFIG["animation_fps"])

    def refresh_window_flags(self) -> None:
        flags = Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool
        if self.controller.settings.always_on_top:
            flags |= Qt.WindowType.WindowStaysOnTopHint
        self.setWindowFlags(flags)
        if self.isVisible():
            self.show()

    def refresh_sprite(self) -> None:
        if self.controller.is_hatched:
            self.frames = list_frames("cats/walk")
        else:
            self.frames = [asset_path(self.controller.current_egg_stage()["image"])]
        self.frame_index = 0
        self.next_frame()

    def next_frame(self) -> None:
        if not self.frames:
            return
        pixmap = QPixmap(str(self.frames[self.frame_index % len(self.frames)]))
        pixmap = pixmap.scaled(
            self.width(),
            self.height(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.label.setPixmap(pixmap)
        self.label.setGeometry(0, 0, self.width(), self.height())
        self.frame_index += 1

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.press_global = event.globalPosition().toPoint()
            self.drag_offset = self.press_global - self.pos()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self.drag_offset is not None:
            self.move(event.globalPosition().toPoint() - self.drag_offset)
            self.moved.emit()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if self.drag_offset is not None:
            moved_far = bool(self.press_global and (event.globalPosition().toPoint() - self.press_global).manhattanLength() > 4)
            self.drag_offset = None
            self.press_global = None
            self.controller.settings.pet_position_x = self.x()
            self.controller.settings.pet_position_y = self.y()
            self.controller.save_settings()
            if not moved_far:
                self.clicked.emit()

    def _restore_position(self) -> None:
        screen = self.screen().availableGeometry() if self.screen() else None
        x = self.controller.settings.pet_position_x
        y = self.controller.settings.pet_position_y
        if x is None or y is None:
            if screen:
                x = screen.right() - self.width() - 48
                y = screen.bottom() - self.height() - 72
            else:
                x, y = 900, 520
        self.move(x, y)
