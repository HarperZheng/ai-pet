from __future__ import annotations

from PySide6.QtGui import QAction, QIcon, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon


class TrayIcon(QSystemTrayIcon):
    def __init__(self, pet, chat, settings) -> None:
        pixmap = QPixmap("eggs/1.png")
        super().__init__(QIcon(pixmap))
        self.pet = pet
        self.chat = chat
        self.settings = settings
        menu = QMenu()
        open_chat = QAction("打开对话窗口")
        open_chat.triggered.connect(chat.show_welcome)
        pet_status = QAction("宠物状态")
        pet_status.triggered.connect(chat.show_welcome)
        open_settings = QAction("设置")
        open_settings.triggered.connect(settings.show)
        quit_action = QAction("退出")
        quit_action.triggered.connect(QApplication.quit)
        for action in (open_chat, pet_status, open_settings, quit_action):
            menu.addAction(action)
        self.setContextMenu(menu)
        self.setToolTip("AI Pet Agent")
        self.activated.connect(self._activated)

    def _activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.chat.show_welcome()
