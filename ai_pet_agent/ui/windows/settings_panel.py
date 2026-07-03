from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QLabel,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
    QLineEdit,
)

from ai_pet_agent.analytics.tracker import EventTracker
from ai_pet_agent.config.settings import WINDOW_CONFIG
from ai_pet_agent.core.app import AppController
from ai_pet_agent.config.settings import AI_CONFIG


class SettingsPanel(QWidget):
    settings_changed = Signal()
    quit_requested = Signal()

    def __init__(self, controller: AppController) -> None:
        super().__init__()
        self.controller = controller
        self.setWindowTitle("AI Pet Agent 设置")
        self.resize(WINDOW_CONFIG["settings_width"], WINDOW_CONFIG["settings_height"])
        layout = QVBoxLayout(self)
        tabs = QTabWidget()
        tabs.addTab(self._general_tab(), "通用")
        tabs.addTab(self._profile_tab(), "画像与隐私")
        tabs.addTab(self._appearance_tab(), "外观")
        tabs.addTab(self._about_tab(), "关于")
        layout.addWidget(tabs)

    def show_near_pet(self) -> None:
        self.show()
        self.raise_()

    def _general_tab(self) -> QWidget:
        tab = QWidget()
        form = QFormLayout(tab)
        proactive = QCheckBox("允许主动聊天")
        proactive.setChecked(self.controller.settings.proactive_enabled)
        proactive.toggled.connect(lambda value: self._set("proactive_enabled", value))
        always_on_top = QCheckBox("桌宠置顶")
        always_on_top.setChecked(self.controller.settings.always_on_top)
        always_on_top.toggled.connect(lambda value: self._set("always_on_top", value))
        auto_start = QCheckBox("开机自启（M0仅保存配置）")
        auto_start.setChecked(self.controller.settings.auto_start)
        auto_start.toggled.connect(lambda value: self._set("auto_start", value))
        freq = QComboBox()
        freq.addItems(["high", "medium", "low", "off"])
        freq.setCurrentText(self.controller.settings.notification_frequency)
        freq.currentTextChanged.connect(lambda value: self._set("notification_frequency", value))
        api_key = QLineEdit()
        api_key.setEchoMode(QLineEdit.Password)
        api_key.setPlaceholderText("请输入 Moonshot API Key")
        # api_key.setText(self.controller.settings.api_key)
        api_key.textChanged.connect(
            lambda value: self._set_api_key(value)
        )
        
        form.addRow("主动聊天", proactive)
        form.addRow("API Key", api_key)
        form.addRow("频率", freq)
        form.addRow("显示", always_on_top)
        form.addRow("启动", auto_start)
        quit_button = QPushButton("退出应用")
        quit_button.clicked.connect(self.quit_requested.emit)
        form.addRow("应用", quit_button)
        return tab

    def _profile_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        self.profile_label = QLabel()
        self.profile_label.setWordWrap(True)
        layout.addWidget(self.profile_label)
        delete = QPushButton("删除画像与对话")
        delete.clicked.connect(self._delete_profile)
        layout.addWidget(delete)
        layout.addStretch()
        self._refresh_profile_label()
        return tab

    def _appearance_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.addWidget(QLabel("M0 使用像素猫模板与现有 eggs/cats 素材。后续可在这里切换宠物形象、主题和透明度。"))
        layout.addStretch()
        return tab

    def _about_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.addWidget(QLabel("AI Pet Agent M0\n这是AI宠物，不是真人或真实生命。"))
        layout.addWidget(QLabel(f"本地埋点摘要：{EventTracker().summary()}"))
        layout.addStretch()
        return tab

    def _set(self, attr: str, value: object) -> None:
        setattr(self.controller.settings, attr, value)
        self.controller.save_settings()
        self.settings_changed.emit()

    def _delete_profile(self) -> None:
        self.controller.reset_all()
        self._refresh_profile_label()
        self.settings_changed.emit()

    def _refresh_profile_label(self) -> None:
        profile = self.controller.profile_manager.get_profile()
        if not profile:
            self.profile_label.setText("尚未生成画像。完成孵化后，这里会展示场景、风格、兴趣和提醒偏好。")
            return
        self.profile_label.setText(
            "当前画像\n"
            f"场景：{'、'.join(profile.scene_tags)}\n"
            f"风格：{'、'.join(profile.style_tags)}\n"
            f"兴趣：{'、'.join(profile.interest_tags)}\n"
            f"置信度：{profile.confidence:.0%}\n"
            f"更新：{profile.updated_at}"
        )

    def _set_api_key(self, value: str):
        value = value.strip()

        # 更新运行时配置
        AI_CONFIG["api_key"] = value

        # 更新 KimiClient
        self.controller.ai.api_key = value

        # 保存配置（如果已有）
        self.controller.settings.api_key = value
        self.controller.save_settings()

        self.settings_changed.emit()