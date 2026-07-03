from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ai_pet_agent.config.settings import HATCH_CONFIG, SUGGESTED_PROMPTS, WINDOW_CONFIG
from ai_pet_agent.core.app import AppController


class ChatBubbleWindow(QWidget):
    message_sent = Signal(str)
    settings_requested = Signal()
    profile_reset_requested = Signal()
    quit_requested = Signal()

    def __init__(self, controller: AppController) -> None:
        super().__init__()
        self.controller = controller
        self.setFixedSize(WINDOW_CONFIG["chat_bubble_width"], WINDOW_CONFIG["chat_bubble_height"])
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint)
        self.root = QVBoxLayout(self)
        self.root.setContentsMargins(8, 8, 8, 8)
        self.status = QLabel()
        self.status.setObjectName("statusBubble")
        self.root.addWidget(self.status)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        # 背景透明
        # self.scroll.viewport().setStyleSheet("background: transparent;")

        self.messages_box = QWidget()
        self.messages_layout = QVBoxLayout(self.messages_box)
        self.messages_layout.addStretch()
        self.scroll.setWidget(self.messages_box)
        self.root.addWidget(self.scroll, 1)
        self.prompt_row = QHBoxLayout()
        for prompt in SUGGESTED_PROMPTS:
            button = QPushButton(prompt)
            button.clicked.connect(lambda checked=False, p=prompt: self.submit(p))
            self.prompt_row.addWidget(button)
        self.root.addLayout(self.prompt_row)
        input_row = QHBoxLayout()
        self.input = ChatInput()
        self.input.setPlaceholderText("输入消息...")
        self.input.return_pressed.connect(lambda: self.submit(self.input.text()))
        send = QPushButton("➤")
        send.clicked.connect(lambda: self.submit(self.input.text()))
        settings = QPushButton("设置")
        settings.clicked.connect(self.settings_requested.emit)
        reset = QPushButton("重置")
        reset.clicked.connect(self.profile_reset_requested.emit)
        quit_button = QPushButton("退出")
        quit_button.clicked.connect(self.quit_requested.emit)
        input_row.addWidget(self.input, 1)
        input_row.addWidget(send)
        input_row.addWidget(settings)
        input_row.addWidget(reset)
        input_row.addWidget(quit_button)
        self.root.addLayout(input_row)
        self.setStyleSheet(STYLE)
        self.refresh_status()

    def show_welcome(self) -> None:
        self.attach_to_pet()
        if len(self.controller.conversation.messages) == 0:
            self.add_message("assistant", "你好呀！我是你的小伙伴。和我聊满几轮，我会孵化成更懂你的AI宠物。")
        self.show()
        self.raise_()
        self.input.setFocus()

    def show_proactive(self, text: str) -> None:
        self.attach_to_pet()
        self.add_message("assistant", text)
        self.show()
        self.raise_()

    def attach_to_pet(self) -> None:
        from PySide6.QtWidgets import QApplication

        pet_window = next((w for w in QApplication.topLevelWidgets() if w.__class__.__name__ == "PetWindow"), None)
        if pet_window is None:
            return
        x = max(20, pet_window.x() - self.width() - 16)
        y = max(20, pet_window.y() - 120)
        self.move(x, y)

    def submit(self, text: str) -> None:
        content = text.strip()
        if not content:
            return
        self.input.clear()
        self.add_message("user", content)
        self.message_sent.emit(content)

    def add_message(self, role: str, text: str) -> None:
        label = QLabel(text)
        label.setWordWrap(True)
        label.setObjectName("userMsg" if role == "user" else "aiMsg")
        self.messages_layout.insertWidget(self.messages_layout.count() - 1, label)
        self.scroll.verticalScrollBar().setValue(self.scroll.verticalScrollBar().maximum())

    def clear_messages(self) -> None:
        while self.messages_layout.count() > 1:
            item = self.messages_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def refresh_status(self) -> None:
        required = HATCH_CONFIG["required_rounds"]
        if self.controller.is_hatched:
            profile = self.controller.profile_manager.get_profile()
            tags = "、".join(profile.scene_tags + profile.style_tags) if profile else "温柔、可靠"
            self.status.setText(f"🐱 阿绵已孵化｜画像：{tags}")
        else:
            self.status.setText(f"🥚 和我聊聊，我会慢慢长大｜当前：{self.controller.round_count}/{required}轮")


class ChatInput(QLineEdit):
    return_pressed = Signal()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.return_pressed.emit()
            return
        super().keyPressEvent(event)


STYLE = """
QWidget { background: transparent; font-family: "Microsoft YaHei", "Segoe UI"; font-size: 13px; color: #111827; }
QScrollArea { background: transparent; }
QLabel#statusBubble, QLabel#aiMsg, QLabel#userMsg, QLineEdit {
    background: rgba(255, 255, 255, 235);
    border: 2px solid #2447d8;
    border-radius: 4px;
    padding: 12px;
}
QLabel#userMsg { background: rgba(235, 242, 255, 240); margin-left: 48px; }
QLabel#aiMsg { margin-right: 32px; }

QPushButton {
    background: rgba(255, 255, 255, 238);
    border: 1px solid #2447d8;
    border-radius: 4px;
    padding: 8px;
}
QPushButton:hover { background: #eef4ff; }
"""
