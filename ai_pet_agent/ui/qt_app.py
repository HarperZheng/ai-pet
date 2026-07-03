from __future__ import annotations

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

from ai_pet_agent.core.app import AppController
from ai_pet_agent.ui.windows.chat_bubble import ChatBubbleWindow
from ai_pet_agent.ui.windows.hatch_window import HatchWindow
from ai_pet_agent.ui.windows.pet_window import PetWindow
from ai_pet_agent.ui.windows.settings_panel import SettingsPanel
from ai_pet_agent.ui.widgets.tray_icon import TrayIcon


class QtRuntime:
    def __init__(self, controller: AppController) -> None:
        self.controller = controller
        self.pet = PetWindow(controller)
        self.chat = ChatBubbleWindow(controller)
        self.settings = SettingsPanel(controller)
        self.hatch = HatchWindow(controller)
        self.tray = TrayIcon(self.pet, self.chat, self.settings)
        self.pet.clicked.connect(self.toggle_chat)
        self.chat.message_sent.connect(self.handle_message)
        self.chat.settings_requested.connect(self.settings.show_near_pet)
        self.chat.profile_reset_requested.connect(self.handle_profile_reset)
        self.chat.quit_requested.connect(QApplication.quit)
        self.settings.settings_changed.connect(self.pet.refresh_window_flags)
        self.settings.quit_requested.connect(QApplication.quit)
        self.pet.moved.connect(self.chat.attach_to_pet)
        self.proactive_timer = QTimer()
        self.proactive_timer.setInterval(60_000)
        self.proactive_timer.timeout.connect(self.maybe_show_proactive)

    def start(self) -> None:
        self.pet.show()
        self.tray.show()
        self.proactive_timer.start()

    def toggle_chat(self) -> None:
        if self.chat.isVisible():
            self.chat.hide()
        else:
            self.chat.attach_to_pet()
            self.chat.show_welcome()

    def handle_message(self, text: str) -> None:
        reply, hatched_now = self.controller.send_user_message(text)
        self.chat.add_message("assistant", reply)
        self.pet.refresh_sprite()
        self.chat.refresh_status()
        if hatched_now:
            self.hatch.play()
            self.pet.refresh_sprite()

    def handle_profile_reset(self) -> None:
        self.controller.reset_all()
        self.chat.clear_messages()
        self.pet.refresh_sprite()
        self.chat.refresh_status()

    def maybe_show_proactive(self) -> None:
        message = self.controller.proactive_message()
        if message:
            self.chat.show_proactive(message)


def run_qt_app(argv: list[str], controller: AppController) -> int:
    app = QApplication(argv)
    app.setQuitOnLastWindowClosed(False)
    runtime = QtRuntime(controller)
    runtime.start()
    return app.exec()
