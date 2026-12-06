from PySide6.QtWidgets import QMenu, QSystemTrayIcon
from PySide6.QtGui import QIcon, QAction, QPixmap, QPainter, QFontMetrics
from PySide6.QtCore import Qt, Signal

from core.config import VERSION, load_config
from ui.common.style import apply_menu_style


class TrayMenu(QSystemTrayIcon):
    signal_add_window = Signal()
    signal_toggle_on_top = Signal()
    signal_settings = Signal()
    signal_about = Signal()
    signal_quit = Signal()
    signal_show_window = Signal(int)   # 发出窗口 widget_id

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setIcon(self._create_icon())
        self._windows = []
        self._update_tooltip()
        self._create_menu()

    def _create_icon(self) -> QIcon:
        pixmap = QPixmap(32, 32)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setFont(self._get_font(24))
        painter.drawText(pixmap.rect(), Qt.AlignCenter, "💱")
        painter.end()
        return QIcon(pixmap)

    def _get_font(self, size: int):
        from PySide6.QtGui import QFont

        font = QFont("Segoe UI Emoji", size)
        return font

    def _create_menu(self):
        menu = QMenu()

        self.action_add = QAction("➕ 新增窗口", self)
        self.action_add.triggered.connect(self.signal_add_window.emit)

        self.action_on_top = QAction("📌 窗口置顶", self)
        self.action_on_top.setCheckable(True)
        self.action_on_top.triggered.connect(self.signal_toggle_on_top.emit)

        # 显示窗口子菜单（初始为空，运行时动态填充）
        self.menu_show_windows = QMenu("🪟 显示窗口", menu)
        self.menu_show_windows.setToolTipsVisible(True)

        self.action_settings = QAction("⚙️ 设置", self)
        self.action_settings.triggered.connect(self.signal_settings.emit)

        self.action_about = QAction("📋 关于", self)
        self.action_about.triggered.connect(self.signal_about.emit)

        self.action_quit = QAction("❌ 退出", self)
        self.action_quit.triggered.connect(self.signal_quit.emit)

        menu.addAction(self.action_add)
        menu.addMenu(self.menu_show_windows)
        menu.addAction(self.action_on_top)
        menu.addSeparator()
        menu.addAction(self.action_settings)
        menu.addAction(self.action_about)
        menu.addSeparator()
        menu.addAction(self.action_quit)

        self.setContextMenu(menu)

        # 右键菜单弹出前刷新窗口列表
        menu.aboutToShow.connect(self._on_menu_about_to_show)

        self.activated.connect(self._on_activated)



    def set_windows(self, windows: list):
        """注入当前所有 WidgetWindow 实例，用于构建显示窗口子菜单"""
        self._windows = windows
        self._update_tooltip()

    def _on_menu_about_to_show(self):
        """右键菜单即将显示时，动态刷新「显示窗口」子菜单并应用字体样式"""
        self._refresh_show_windows_menu()
        apply_menu_style(self.contextMenu(), load_config().get("global", {}))

    def _refresh_show_windows_menu(self):
        self.menu_show_windows.clear()

        if not self._windows:
            empty_action = QAction("（无打开的窗口）", self)
            empty_action.setEnabled(False)
            self.menu_show_windows.addAction(empty_action)
            return

        for window in self._windows:
            base = getattr(window, "base_currency", "?")
            target = getattr(window, "target_currency", "?")
            label = f"💱 {base} → {target}"
            action = QAction(label, self)
            wid = getattr(window, "widget_id", None)
            # 捕获当前 window 的引用（避免循环变量问题）
            action.triggered.connect(
                lambda checked=False, w=window: self._show_window(w)
            )
            self.menu_show_windows.addAction(action)

        # 全部显示
        if len(self._windows) > 1:
            self.menu_show_windows.addSeparator()
            action_all = QAction("📋 显示全部窗口", self)
            action_all.triggered.connect(self._show_all_windows)
            self.menu_show_windows.addAction(action_all)

    def _show_window(self, window):
        """将目标窗口带到前台"""
        window.showNormal()
        window.raise_()
        window.activateWindow()

    def _show_all_windows(self):
        for window in self._windows:
            window.showNormal()
            window.raise_()
            window.activateWindow()

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            # 双击托盘图标显示全部窗口
            self._show_all_windows()

    def set_on_top_checked(self, checked: bool):
        self.action_on_top.setChecked(checked)

    def _update_tooltip(self):
        """更新系统托盘tooltip，显示版本号和当前窗口货币对列表"""
        lines = ["ITGeeker Exchange Widget", f"v{VERSION}"]
        
        if not self._windows:
            lines.append("窗口: 无")
        else:
            lines.append(f"窗口: {len(self._windows)} 个")
            lines.append("")  # 空行分隔
            for window in self._windows:
                base = getattr(window, "base_currency", "?")
                target = getattr(window, "target_currency", "?")
                lines.append(f"  {base} → {target}")
        
        self.setToolTip("\n".join(lines))
