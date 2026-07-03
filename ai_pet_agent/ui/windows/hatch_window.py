from __future__ import annotations

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from ai_pet_agent.animation.frame_loader import asset_path
from ai_pet_agent.config.settings import HATCH_CONFIG
from ai_pet_agent.core.app import AppController


class HatchWindow(QWidget):
    def __init__(self, controller: AppController) -> None:
        super().__init__()
        self.controller = controller
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.label = QLabel("正在孵化...")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout = QVBoxLayout(self)
        layout.addWidget(self.label)
        self.setStyleSheet(
            "QLabel { background: rgba(255,255,255,240); border: 2px solid #2447d8; "
            "border-radius: 6px; padding: 24px; font: 18px 'Microsoft YaHei'; color: #0f1f8f; }"
        )

    def play(self) -> None:
        self.resize(360, 260)
        screen = self.screen().availableGeometry() if self.screen() else None
        if screen:
            self.move(screen.center().x() - self.width() // 2, screen.center().y() - self.height() // 2)
        pixmap = QPixmap(str(asset_path("cats/walk/walk_01_transparent.png"))).scaled(
            140, 160, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
        )
        self.label.setPixmap(pixmap)
        self.label.setText("孵化成功！阿绵来啦。")
        self.show()
        QTimer.singleShot(HATCH_CONFIG["animation_duration_ms"], self.hide)
