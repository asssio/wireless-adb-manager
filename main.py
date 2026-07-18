"""PySide6 图形界面入口。"""

from __future__ import annotations

import shlex
import sys
from pathlib import Path

from PySide6.QtCore import QEvent, QObject, Qt, QThread, Signal, Slot
from PySide6.QtGui import QColor, QFont, QIcon, QMouseEvent, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QGraphicsDropShadowEffect,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QStackedLayout,
    QStatusBar,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from adb_core import AdbError, UsbRequiredError, WirelessAdb


APP_DIR = Path(__file__).resolve().parent


APP_STYLESHEET = """
QMainWindow {
    background: transparent;
}

QWidget#appRoot {
    background: transparent;
    color: #20242a;
}

QFrame#windowSurface {
    background: #f4f6f8;
    border: 1px solid #d5dae1;
    border-radius: 12px;
}

QFrame#windowSurface[windowMode="maximized"] {
    border: none;
    border-radius: 0;
}

QFrame#titleBar {
    background: #fbfcfd;
    border: none;
    border-bottom: 1px solid #e1e5ea;
    border-top-left-radius: 11px;
    border-top-right-radius: 11px;
}

QFrame#titleBar[windowMode="maximized"] {
    border-top-left-radius: 0;
    border-top-right-radius: 0;
}

QWidget#contentArea {
    background: #f4f6f8;
}

QWidget {
    font-family: "Segoe UI", "Microsoft YaHei UI";
    font-size: 13px;
}

QLabel#appTitle {
    color: #171a1f;
    font-size: 16px;
    font-weight: 600;
}

QLabel#statusDescription,
QLabel#fieldHint,
QLabel#logHint {
    color: #68717d;
}

QLabel#sectionTitle {
    color: #20242a;
    font-size: 14px;
    font-weight: 600;
}

QLabel#fieldLabel {
    color: #3f4752;
    font-size: 12px;
}

QLabel#statusText {
    color: #303741;
    font-weight: 600;
}

QLabel#statusDot {
    font-size: 15px;
}

QLabel#statusDot[state="disconnected"] {
    color: #98a1ad;
}

QLabel#statusDot[state="connecting"] {
    color: #0b7a68;
}

QLabel#statusDot[state="connected"] {
    color: #169b62;
}

QLabel#statusDot[state="warning"] {
    color: #d28517;
}

QLabel#statusDot[state="error"] {
    color: #d64545;
}

QLabel#deviceValue {
    color: #303741;
    font-family: "Consolas";
    font-size: 12px;
}

QFrame#panel {
    background: #ffffff;
    border: 1px solid #dfe3e8;
    border-radius: 8px;
}

QFrame#panel[role="primary"] {
    border-color: #d5dfdd;
}

QFrame#panel[role="secondary"] {
    border-color: #e2e6ea;
}

QFrame#emptyLog {
    background: #fbfcfd;
    border: 1px solid #d8dde3;
    border-radius: 4px;
}

QLabel#emptyStateTitle {
    color: #4b5563;
    font-size: 13px;
    font-weight: 600;
}

QLabel#emptyStateText {
    color: #8a94a1;
    font-size: 12px;
}

QFrame#separator {
    background: #e5e8ec;
    border: none;
    max-height: 1px;
}

QLineEdit,
QSpinBox {
    background: #ffffff;
    border: 1px solid #cbd1d8;
    border-radius: 4px;
    color: #20242a;
    min-height: 24px;
    padding: 6px 9px;
    selection-background-color: #0b7a68;
    selection-color: #ffffff;
}

QLineEdit:hover,
QSpinBox:hover {
    border-color: #aeb6c0;
}

QLineEdit:focus,
QSpinBox:focus {
    border-color: #0b7a68;
}

QLineEdit:disabled,
QSpinBox:disabled {
    background: #f1f3f5;
    border-color: #dfe3e8;
    color: #8c949f;
}

QSpinBox::up-button,
QSpinBox::down-button {
    width: 20px;
    border: none;
    background: transparent;
}

QPushButton {
    min-height: 36px;
    border-radius: 4px;
    padding: 0 15px;
    font-weight: 500;
}

QPushButton#primaryButton {
    background: #0b7a68;
    border: 1px solid #0b7a68;
    color: #ffffff;
}

QPushButton#primaryButton:hover {
    background: #096b5d;
    border-color: #096b5d;
}

QPushButton#primaryButton:pressed {
    background: #075448;
    border-color: #075448;
}

QPushButton#secondaryButton {
    background: #ffffff;
    border: 1px solid #c7cdd5;
    color: #303741;
}

QPushButton#secondaryButton:hover {
    background: #f4f6f8;
    border-color: #aeb6c0;
}

QPushButton#dangerButton {
    background: #ffffff;
    border: 1px solid #d6b3b3;
    color: #b33838;
}

QPushButton#dangerButton:hover {
    background: #fff5f5;
    border-color: #c97d7d;
}

QPushButton#primaryButton:disabled {
    background: #dce5e3;
    border-color: #dce5e3;
    color: #8c9896;
}

QPushButton#secondaryButton:disabled,
QPushButton#dangerButton:disabled {
    background: transparent;
    border-color: #e0e4e8;
    color: #a0a8b2;
}

QPushButton:disabled {
    background: #eef0f2;
    border-color: #dfe3e8;
    color: #9aa2ad;
}

QPushButton#textButton {
    background: transparent;
    border: none;
    color: #52606f;
    min-height: 28px;
    padding: 0 4px;
    font-size: 12px;
}

QPushButton#textButton:hover {
    color: #0b7a68;
}

QPushButton#textButton:disabled {
    background: transparent;
    border: none;
    color: #b0b7c0;
}

QPushButton#windowButton,
QPushButton#closeButton {
    background: transparent;
    border: none;
    border-radius: 4px;
    color: #384250;
    min-width: 36px;
    max-width: 36px;
    min-height: 36px;
    max-height: 36px;
    padding: 0;
    font-family: "Segoe UI Symbol";
    font-size: 17px;
    font-weight: 400;
}

QPushButton#windowButton:hover {
    background: #e9edf2;
}

QPushButton#windowButton:pressed {
    background: #dce2e8;
}

QPushButton#closeButton:hover {
    background: #e81123;
    color: #ffffff;
}

QPushButton#closeButton:pressed {
    background: #c50f1f;
    color: #ffffff;
}

QProgressBar {
    background: #e8ebef;
    border: none;
    border-radius: 1px;
    max-height: 3px;
    min-height: 3px;
}

QProgressBar::chunk {
    background: #0b7a68;
}

QTextEdit {
    background: #fbfcfd;
    border: 1px solid #d8dde3;
    border-radius: 4px;
    color: #303741;
    padding: 9px;
    selection-background-color: #d4ece7;
    selection-color: #20242a;
}

QTextEdit:focus {
    border-color: #aeb6c0;
}

QScrollBar:vertical {
    background: transparent;
    width: 10px;
    margin: 3px 1px;
}

QScrollBar::handle:vertical {
    background: #c3c9d0;
    border-radius: 4px;
    min-height: 26px;
}

QScrollBar::handle:vertical:hover {
    background: #aab2bc;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical {
    background: transparent;
    border: none;
}

QStatusBar#appStatusBar {
    background: #f9fafb;
    border-top: 1px solid #e0e4e8;
    border-bottom-left-radius: 11px;
    border-bottom-right-radius: 11px;
    color: #6e7782;
    padding-left: 13px;
}

QStatusBar#appStatusBar::item {
    border: none;
}

QStatusBar#appStatusBar[windowMode="maximized"] {
    border-bottom-left-radius: 0;
    border-bottom-right-radius: 0;
}

QSizeGrip {
    background: transparent;
}

QToolTip {
    background: #ffffff;
    border: 1px solid #bfc6ce;
    color: #20242a;
    padding: 5px;
}
"""


class ConnectWorker(QObject):
    log = Signal(str)
    connected = Signal(str, bool)
    usb_required = Signal(str)
    failed = Signal(str)
    finished = Signal()

    def __init__(self, port: int, scrcpy_args: list[str], launch_scrcpy: bool) -> None:
        super().__init__()
        self.port = port
        self.scrcpy_args = scrcpy_args
        self.launch_scrcpy = launch_scrcpy

    @Slot()
    def run(self) -> None:
        try:
            core = WirelessAdb(APP_DIR, self.log.emit, self.port)
            info = core.connect()
            if self.launch_scrcpy:
                core.start_scrcpy(info.endpoint, self.scrcpy_args)
            self.connected.emit(info.endpoint, info.reused)
        except UsbRequiredError as error:
            self.usb_required.emit(str(error))
        except (AdbError, OSError, ValueError) as error:
            self.failed.emit(str(error))
        finally:
            self.finished.emit()


class WindowTitleBar(QFrame):
    """可拖动的无边框窗口标题栏。"""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._drag_offset = None

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            window = self.window()
            if window.isMaximized() and hasattr(window, "toggle_maximize"):
                horizontal_ratio = event.position().x() / max(1, self.width())
                window.toggle_maximize()
                restored_x = int(event.globalPosition().x() - window.width() * horizontal_ratio)
                window.move(restored_x, int(event.globalPosition().y() - event.position().y()))
            self._drag_offset = event.globalPosition().toPoint() - window.pos()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._drag_offset is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.window().move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        self._drag_offset = None
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton and hasattr(self.window(), "toggle_maximize"):
            self.window().toggle_maximize()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__(
            None,
            Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
        self.thread: QThread | None = None
        self.worker: ConnectWorker | None = None
        self.endpoint = ""
        self.visual_state = "disconnected"

        self.setWindowTitle("无线 ADB")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMinimumSize(744, 564)
        self.resize(844, 644)

        icon_path = APP_DIR / "scrcpy.png"
        if icon_path.is_file():
            self.setWindowIcon(QIcon(str(icon_path)))

        root = QWidget()
        root.setObjectName("appRoot")
        page = QVBoxLayout(root)
        page.setContentsMargins(14, 14, 14, 14)
        page.setSpacing(0)
        self.shell_layout = page

        window_surface = QFrame()
        window_surface.setObjectName("windowSurface")
        self.window_surface = window_surface
        surface_layout = QVBoxLayout(window_surface)
        surface_layout.setContentsMargins(1, 1, 1, 1)
        surface_layout.setSpacing(0)
        self.surface_layout = surface_layout

        window_shadow = QGraphicsDropShadowEffect(window_surface)
        window_shadow.setBlurRadius(24)
        window_shadow.setOffset(0, 4)
        window_shadow.setColor(QColor(15, 23, 42, 52))
        window_surface.setGraphicsEffect(window_shadow)
        self.window_shadow = window_shadow
        page.addWidget(window_surface)

        title_bar = WindowTitleBar()
        title_bar.setObjectName("titleBar")
        title_bar.setFixedHeight(50)
        self.title_bar = title_bar
        header = QHBoxLayout(title_bar)
        header.setContentsMargins(15, 0, 7, 0)
        header.setSpacing(9)

        logo = QLabel()
        logo.setFixedSize(26, 26)
        logo.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        if icon_path.is_file():
            logo.setPixmap(
                QPixmap(str(icon_path)).scaled(
                    26,
                    26,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )

        title = QLabel("无线 ADB")
        title.setObjectName("appTitle")
        title.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        minimize_button = QPushButton("−")
        minimize_button.setObjectName("windowButton")
        minimize_button.setAccessibleName("最小化窗口")
        minimize_button.setToolTip("最小化")
        minimize_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        minimize_button.setCursor(Qt.CursorShape.PointingHandCursor)
        minimize_button.clicked.connect(self.showMinimized)

        self.maximize_button = QPushButton("□")
        self.maximize_button.setObjectName("windowButton")
        self.maximize_button.setAccessibleName("最大化窗口")
        self.maximize_button.setToolTip("最大化")
        self.maximize_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.maximize_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.maximize_button.clicked.connect(self.toggle_maximize)

        close_button = QPushButton("×")
        close_button.setObjectName("closeButton")
        close_button.setAccessibleName("关闭窗口")
        close_button.setToolTip("关闭")
        close_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        close_button.setCursor(Qt.CursorShape.PointingHandCursor)
        close_button.clicked.connect(self.close)

        header.addWidget(logo)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(minimize_button)
        header.addWidget(self.maximize_button)
        header.addWidget(close_button)
        surface_layout.addWidget(title_bar)

        content = QWidget()
        content.setObjectName("contentArea")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(24, 18, 24, 18)
        content_layout.setSpacing(14)

        connection_panel = QFrame()
        connection_panel.setObjectName("panel")
        connection_panel.setProperty("role", "primary")
        connection_layout = QVBoxLayout(connection_panel)
        connection_layout.setContentsMargins(20, 17, 20, 18)
        connection_layout.setSpacing(13)

        connection_title = QLabel("连接")
        connection_title.setObjectName("sectionTitle")
        connection_layout.addWidget(connection_title)

        device_row = QHBoxLayout()
        device_row.setSpacing(24)

        state_copy = QVBoxLayout()
        state_copy.setSpacing(2)
        state_line = QHBoxLayout()
        state_line.setSpacing(6)
        self.status_dot = QLabel("●")
        self.status_dot.setObjectName("statusDot")
        self.status_dot.setFixedWidth(11)
        self.status_title = QLabel()
        self.status_title.setObjectName("statusText")
        state_line.addWidget(self.status_dot)
        state_line.addWidget(self.status_title)
        state_line.addStretch()
        self.status_description = QLabel()
        self.status_description.setObjectName("statusDescription")
        state_copy.addLayout(state_line)
        state_copy.addWidget(self.status_description)

        endpoint_copy = QVBoxLayout()
        endpoint_copy.setSpacing(2)
        endpoint_label = QLabel("设备地址")
        endpoint_label.setObjectName("fieldLabel")
        self.device = QLabel("—")
        self.device.setObjectName("deviceValue")
        self.device.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        endpoint_copy.addWidget(endpoint_label)
        endpoint_copy.addWidget(self.device)

        device_row.addLayout(state_copy, 1)
        device_row.addLayout(endpoint_copy)
        connection_layout.addLayout(device_row)

        separator = QFrame()
        separator.setObjectName("separator")
        separator.setFrameShape(QFrame.Shape.HLine)
        connection_layout.addWidget(separator)

        form = QGridLayout()
        form.setContentsMargins(0, 0, 0, 0)
        form.setHorizontalSpacing(14)
        form.setVerticalSpacing(5)

        port_label = QLabel("ADB 端口")
        port_label.setObjectName("fieldLabel")
        arguments_label = QLabel("scrcpy 参数")
        arguments_label.setObjectName("fieldLabel")

        self.port = QSpinBox()
        self.port.setRange(1, 65535)
        self.port.setValue(5555)
        self.port.setAccessibleName("ADB 端口")
        self.port.setToolTip("通常保持 5555 即可")

        self.arguments = QLineEdit()
        self.arguments.setPlaceholderText("例如：--max-fps=60 --video-bit-rate=8M")
        self.arguments.setAccessibleName("scrcpy 参数")
        self.arguments.setClearButtonEnabled(True)

        port_hint = QLabel("默认 5555")
        port_hint.setObjectName("fieldHint")
        arguments_hint = QLabel("可选，留空使用默认设置")
        arguments_hint.setObjectName("fieldHint")

        form.addWidget(port_label, 0, 0)
        form.addWidget(arguments_label, 0, 1)
        form.addWidget(self.port, 1, 0)
        form.addWidget(self.arguments, 1, 1)
        form.addWidget(port_hint, 2, 0)
        form.addWidget(arguments_hint, 2, 1)
        form.setColumnMinimumWidth(0, 126)
        form.setColumnStretch(1, 1)
        connection_layout.addLayout(form)

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setTextVisible(False)
        self.progress.hide()
        connection_layout.addWidget(self.progress)

        self.connect_button = QPushButton("连接并启动 scrcpy")
        self.connect_button.setObjectName("primaryButton")
        self.connect_button.setDefault(True)
        self.connect_only_button = QPushButton("仅连接")
        self.connect_only_button.setObjectName("secondaryButton")
        self.disconnect_button = QPushButton("断开连接")
        self.disconnect_button.setObjectName("dangerButton")
        self.disconnect_button.setEnabled(False)

        self.connect_button.clicked.connect(lambda: self.begin_connect(True))
        self.connect_only_button.clicked.connect(lambda: self.begin_connect(False))
        self.disconnect_button.clicked.connect(self.disconnect)

        buttons = QHBoxLayout()
        buttons.setSpacing(9)
        buttons.addWidget(self.connect_button)
        buttons.addWidget(self.connect_only_button)
        buttons.addStretch()
        buttons.addWidget(self.disconnect_button)
        connection_layout.addLayout(buttons)
        content_layout.addWidget(connection_panel)

        log_panel = QFrame()
        log_panel.setObjectName("panel")
        log_panel.setProperty("role", "secondary")
        log_layout = QVBoxLayout(log_panel)
        log_layout.setContentsMargins(20, 16, 20, 18)
        log_layout.setSpacing(9)

        log_header = QHBoxLayout()
        log_titles = QVBoxLayout()
        log_titles.setSpacing(1)
        log_title = QLabel("运行日志")
        log_title.setObjectName("sectionTitle")
        log_hint = QLabel("连接过程和错误信息")
        log_hint.setObjectName("logHint")
        log_titles.addWidget(log_title)
        log_titles.addWidget(log_hint)

        clear_log_button = QPushButton("清空")
        clear_log_button.setObjectName("textButton")
        clear_log_button.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_log_button.clicked.connect(self.log_clear)
        clear_log_button.setEnabled(False)
        self.clear_log_button = clear_log_button

        log_header.addLayout(log_titles)
        log_header.addStretch()
        log_header.addWidget(clear_log_button, 0, Qt.AlignmentFlag.AlignTop)
        log_layout.addLayout(log_header)

        self.log_stack = QStackedLayout()
        self.log_stack.setContentsMargins(0, 0, 0, 0)

        self.empty_log = QFrame()
        self.empty_log.setObjectName("emptyLog")
        empty_layout = QVBoxLayout(self.empty_log)
        empty_layout.setContentsMargins(16, 16, 16, 16)
        empty_layout.setSpacing(4)
        empty_layout.addStretch()
        empty_title = QLabel("暂无日志")
        empty_title.setObjectName("emptyStateTitle")
        empty_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_text = QLabel("连接过程与错误信息会显示在这里")
        empty_text.setObjectName("emptyStateText")
        empty_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.addWidget(empty_title)
        empty_layout.addWidget(empty_text)
        empty_layout.addStretch()

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setFont(QFont("Consolas", 10))
        self.log.setAccessibleName("运行日志")
        self.log_stack.addWidget(self.empty_log)
        self.log_stack.addWidget(self.log)
        self.log_stack.setCurrentWidget(self.empty_log)
        log_layout.addLayout(self.log_stack, 1)
        content_layout.addWidget(log_panel, 1)
        surface_layout.addWidget(content, 1)

        self.app_status = QStatusBar()
        self.app_status.setObjectName("appStatusBar")
        self.app_status.setFixedHeight(26)
        self.app_status.setSizeGripEnabled(True)
        surface_layout.addWidget(self.app_status)

        self.setCentralWidget(root)

        self.set_connection_state("disconnected", "未连接", "首次连接需要 USB 调试授权")
        self.app_status.showMessage("就绪")
        self.sync_window_state()

    def append_log(self, message: str) -> None:
        self.log_stack.setCurrentWidget(self.log)
        self.clear_log_button.setEnabled(True)
        self.log.append(message)

    def log_clear(self) -> None:
        self.log.clear()
        self.log_stack.setCurrentWidget(self.empty_log)
        self.clear_log_button.setEnabled(False)

    def toggle_maximize(self) -> None:
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()
        self.sync_window_state()

    def sync_window_state(self) -> None:
        maximized = self.isMaximized()
        shell_margin = 0 if maximized else 14
        surface_margin = 0 if maximized else 1
        state_value = "maximized" if maximized else "normal"

        self.shell_layout.setContentsMargins(
            shell_margin,
            shell_margin,
            shell_margin,
            shell_margin,
        )
        self.surface_layout.setContentsMargins(
            surface_margin,
            surface_margin,
            surface_margin,
            surface_margin,
        )
        self.window_shadow.setEnabled(not maximized)
        self.window_surface.setProperty("windowMode", state_value)
        self.title_bar.setProperty("windowMode", state_value)
        self.app_status.setProperty("windowMode", state_value)
        self.app_status.setSizeGripEnabled(not maximized)

        self.maximize_button.setText("❐" if maximized else "□")
        self.maximize_button.setAccessibleName("还原窗口" if maximized else "最大化窗口")
        self.maximize_button.setToolTip("还原" if maximized else "最大化")

        self.refresh_style(self.window_surface)
        self.refresh_style(self.title_bar)
        self.refresh_style(self.app_status)

    def changeEvent(self, event: QEvent) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.WindowStateChange and hasattr(self, "maximize_button"):
            self.sync_window_state()

    @staticmethod
    def refresh_style(widget: QWidget) -> None:
        widget.style().unpolish(widget)
        widget.style().polish(widget)

    def set_connection_state(self, state: str, title: str, description: str) -> None:
        self.visual_state = state
        self.status_dot.setProperty("state", state)
        self.status_title.setText(title)
        self.status_description.setText(description)
        self.refresh_style(self.status_dot)

    def set_busy(self, busy: bool) -> None:
        self.connect_button.setEnabled(not busy)
        self.connect_only_button.setEnabled(not busy)
        self.disconnect_button.setEnabled(not busy and bool(self.endpoint))
        self.port.setEnabled(not busy)
        self.arguments.setEnabled(not busy)
        self.progress.setVisible(busy)
        self.connect_button.setText("正在连接…" if busy else "连接并启动 scrcpy")

        if busy:
            self.set_connection_state("connecting", "正在连接", "正在检测设备…")
            self.device.setText("—")
            self.app_status.showMessage("正在建立连接……")
        elif self.visual_state == "connected":
            self.app_status.showMessage(f"已连接到 {self.endpoint}")
        elif self.visual_state == "warning":
            self.app_status.showMessage("等待 USB 连接与调试授权")
        elif self.visual_state == "error":
            self.app_status.showMessage("连接失败，请检查运行日志")
        else:
            self.app_status.showMessage("就绪")

    def begin_connect(self, launch_scrcpy: bool) -> None:
        try:
            args = shlex.split(self.arguments.text(), posix=False)
        except ValueError as error:
            QMessageBox.warning(self, "参数错误", str(error))
            return

        self.set_busy(True)
        self.append_log("\n========== 开始 ==========")
        self.thread = QThread(self)
        self.worker = ConnectWorker(self.port.value(), args, launch_scrcpy)
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.worker.log.connect(self.append_log)
        self.worker.connected.connect(self.on_connected)
        self.worker.usb_required.connect(self.on_usb_required)
        self.worker.failed.connect(self.on_failed)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.thread.finished.connect(lambda: self.set_busy(False))
        self.thread.start()

    @Slot(str, bool)
    def on_connected(self, endpoint: str, reused: bool) -> None:
        self.endpoint = endpoint
        self.device.setText(endpoint)
        self.disconnect_button.setEnabled(True)
        mode = "复用已有连接" if reused else "USB 初始化完成"
        self.set_connection_state("connected", "已连接", mode)
        self.app_status.showMessage(f"已连接到 {endpoint}")
        self.append_log(f"成功：{endpoint}（{mode}）")

    @Slot(str)
    def on_usb_required(self, message: str) -> None:
        self.append_log("需要 USB：" + message)
        self.device.setText("—")
        self.set_connection_state("warning", "需要 USB 授权", "连接数据线并允许 USB 调试")
        QMessageBox.information(
            self,
            "需要重新插入 USB",
            message + "\n\n插好并完成授权后，再点击“连接并启动 scrcpy”。",
        )

    @Slot(str)
    def on_failed(self, message: str) -> None:
        self.append_log("错误：" + message)
        self.device.setText("—")
        self.set_connection_state("error", "连接失败", "请查看下方日志")
        QMessageBox.critical(self, "连接失败", message)

    @Slot()
    def disconnect(self) -> None:
        if not self.endpoint:
            return
        try:
            core = WirelessAdb(APP_DIR, self.append_log, self.port.value())
            core.disconnect(self.endpoint)
            self.endpoint = ""
            self.device.setText("—")
            self.disconnect_button.setEnabled(False)
            self.set_connection_state("disconnected", "未连接", "无线 ADB 已断开")
            self.app_status.showMessage("无线 ADB 已断开")
        except AdbError as error:
            QMessageBox.critical(self, "断开失败", str(error))


def main() -> int:
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))
    app.setStyleSheet(APP_STYLESHEET)
    window = MainWindow()
    window.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, False)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
