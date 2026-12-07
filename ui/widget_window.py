from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QDialog,
    QListWidget,
    QComboBox,
    QSizePolicy,
    QSizeGrip,
    QApplication,
)
from PySide6.QtCore import Qt, QTimer, Signal, QPoint, QRect
from PySide6.QtGui import QMouseEvent, QFont, QPixmap, QIcon

from ui.widgets.rate_display import RateDisplay
from ui.widgets.change_display import ChangeDisplay
from ui.widgets.converter_input import ConverterInput
from core.rate_fetcher import RateFetcher, calculate_change
from core.config import load_config, save_config, VERSION, resolve_font_size
from core.currency_manager import CurrencyManager
from core.geometry import screen_key, find_screen, native_move_to, DisplayChangeFilter
from ui.common.style import apply_menu_style, show_about_dialog
import os
import sys


def _resource_path(relative_path: str) -> str:
    """获取资源文件绝对路径，兼容 PyInstaller 打包"""
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.dirname(__file__))
    return os.path.join(base_path, relative_path)


def _load_app_icon() -> QIcon:
    """加载程序图标"""
    icon_path = _resource_path(os.path.join("resources", "icon.png"))
    return QIcon(icon_path)


def get_emoji_font(point_size: int = 12):
    font = QFont("Segoe UI Emoji")
    font.setPointSize(point_size)
    return font


def _load_flag_pixmap(currency_code: str, width: int = 32, height: int = 20) -> QPixmap:
    flag_file = _resource_path(os.path.join("flags", f"{currency_code.lower()}.png"))
    pixmap = QPixmap(flag_file)
    if pixmap.isNull():
        return QPixmap()
    return pixmap.scaled(
        width,
        height,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )


class WidgetWindow(QWidget):
    signal_close = Signal()
    signal_toggle_on_top = Signal()
    signal_open_settings = Signal()

    def __init__(self, widget_id: int = 0, base: str = "USD", target: str = "CNY"):
        super().__init__()
        self.widget_id = widget_id
        self.base_currency = base
        self.target_currency = target
        self.on_top = True
        self.opacity = 0.9

        self.rate_fetcher = RateFetcher()
        self.currency_manager = CurrencyManager()

        _g = load_config().get("global", {})
        self._window_resizable = _g.get("window_resizable", True)
        self._content_autofit = _g.get("window_content_autofit", True)
        self.size_grip = None
        self._restoring = False

        self._restore_timer = QTimer(self)
        self._restore_timer.setSingleShot(True)
        self._restore_timer.timeout.connect(self._restore_geometry)

        self._init_ui()
        self._load_geometry()
        self._start_refresh()
        self._create_context_menu()
        self._connect_screen_signals()
        self._install_display_filter()
        self.setMouseTracking(True)
        self.setMinimumSize(self.MIN_WINDOW_WIDTH, self.MIN_WINDOW_HEIGHT)

    def _init_ui(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # 设置窗口标题和图标
        self._update_window_title()
        self.setWindowIcon(_load_app_icon())

        container = QWidget()
        container.setObjectName("widget_container")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(container)

        self._build_content(container)
        self._apply_style()
        self._apply_size_grip()

        self._drag_pos = QPoint()

    def _update_window_title(self):
        """更新窗口标题为货币对格式：货币名称+代码"""
        base_name = self._get_currency_name(self.base_currency)
        target_name = self._get_currency_name(self.target_currency)
        self.setWindowTitle(f"{base_name}{self.base_currency} → {target_name}{self.target_currency}")

    def _get_currency_name(self, currency_code: str) -> str:
        """获取货币名称"""
        name_map = {
            "USD": "美元", "CNY": "人民币", "EUR": "欧元", "JPY": "日元",
            "GBP": "英镑", "HKD": "港币", "AUD": "澳元", "CAD": "加元",
            "SGD": "新加坡元", "CHF": "瑞士法郎", "KRW": "韩元", "THB": "泰铢",
            "RUB": "卢布", "INR": "卢比", "BRL": "雷亚尔", "ZAR": "兰特",
            "MXN": "比索", "NZD": "纽元", "VND": "越南盾", "MYR": "林吉特",
            "IDR": "印尼盾", "PHP": "比索", "AED": "迪拉姆", "SAR": "里亚尔",
            "TWD": "新台币", "MOP": "澳门元", "DKK": "丹麦克朗", "NOK": "挪威克朗",
            "SEK": "瑞典克朗", "PLN": "兹罗提", "CZK": "克朗", "HUF": "福林",
            "ILS": "新谢克尔", "TRY": "里拉", "ARS": "比索", "CLP": "比索",
            "COP": "比索", "PEN": "索尔", "UYU": "比索", "PYG": "瓜拉尼",
            "BOB": "诺", "VEF": "玻利瓦尔", "BTC": "比特币", "ETH": "以太币",
            "XAU": "黄金", "XAG": "白银", "XPT": "铂金", "XPD": "钯金",
        }
        return name_map.get(currency_code, currency_code)

    def _build_content(self, container: QWidget):
        main_layout = QVBoxLayout(container)
        main_layout.setContentsMargins(4, 1, 4, 1)
        main_layout.setSpacing(0)

        rate_container = QFrame()
        rate_container.setObjectName("rate_container")
        rate_layout = QVBoxLayout(rate_container)
        rate_layout.setContentsMargins(0, 0, 0, 0)
        rate_layout.setSpacing(0)

        # Create clickable currency comboboxes
        self.base_currency_combo = QComboBox()
        self.base_currency_combo.setObjectName("base_currency_combo")
        self.base_currency_combo.currentIndexChanged.connect(
            lambda: self._on_currency_changed("base")
        )

        self.target_currency_combo = QComboBox()
        self.target_currency_combo.setObjectName("target_currency_combo")
        self.target_currency_combo.currentIndexChanged.connect(
            lambda: self._on_currency_changed("target")
        )

        self.rate_display = RateDisplay()
        self.change_display = ChangeDisplay()
        self.converter_input = ConverterInput()

        rate_layout.addWidget(self.base_currency_combo)
        rate_layout.addWidget(self.rate_display)
        rate_layout.addWidget(self.target_currency_combo)

        self._rate_container = rate_container
        main_layout.addWidget(rate_container)
        main_layout.addWidget(self.change_display)
        main_layout.addWidget(self.converter_input)
        self._apply_adaptive(self._content_autofit)

    def _populate_currency_combos(self):
        currencies = self.currency_manager.get_enabled_currencies()
        self.base_currency_combo.blockSignals(True)
        self.target_currency_combo.blockSignals(True)

        self.base_currency_combo.clear()
        self.target_currency_combo.clear()

        from PySide6.QtGui import QIcon

        for code, info in currencies.items():
            name = info.get("name", code)
            name_en = info.get("name_en", "")
            display_text = f"{name}/{name_en}"

            flag = info.get("flag", "")
            flag_pixmap = _load_flag_pixmap(flag, 24, 16)

            if not flag_pixmap.isNull():
                icon = QIcon(flag_pixmap)
                self.base_currency_combo.addItem(icon, display_text, code)
                self.target_currency_combo.addItem(icon, display_text, code)
            else:
                self.base_currency_combo.addItem(display_text, code)
                self.target_currency_combo.addItem(display_text, code)

        base_idx = self.base_currency_combo.findData(self.base_currency)
        if base_idx >= 0:
            self.base_currency_combo.setCurrentIndex(base_idx)

        target_idx = self.target_currency_combo.findData(self.target_currency)
        if target_idx >= 0:
            self.target_currency_combo.setCurrentIndex(target_idx)

        self.base_currency_combo.blockSignals(False)
        self.target_currency_combo.blockSignals(False)

    def _update_currency_info(self):
        base_info = self.currency_manager.currencies.get(self.base_currency, {})
        target_info = self.currency_manager.currencies.get(self.target_currency, {})
        self.converter_input.set_currency_info(base_info, target_info)

    def _apply_style(self):
        self.setStyleSheet(
            """
            QWidget#widget_container {
                background-color: rgba(30, 30, 30, 230);
                border: 1px solid #3D3D3D;
                border-radius: 12px;
            }
            QLabel {
                font-family: "Segoe UI Emoji", "Microsoft YaHei", sans-serif;
            }
            QLabel#base_currency_label, QLabel#target_currency_label {
                color: #FFFFFF;
                background-color: transparent;
            }
            QComboBox {
                color: #FFFFFF;
                background-color: #3D3D3D;
                border: 1px solid #4D4D4D;
                border-radius: 2px;
                padding: 0px 6px 0px 24px;
            }
            QComboBox::drop-down {
                border: none;
                width: 16px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 6px solid #808080;
            }
            QComboBox QAbstractItemView {
                background-color: #2D2D2D;
                color: #FFFFFF;
                selection-background-color: #0078D4;
                border: 1px solid #3D3D3D;
            }
            QLabel#arrow_label {
                color: #808080;
                background-color: transparent;
            }
        """
        )

    def _load_geometry(self):
        config = load_config()
        default_w = 260
        default_h = 150
        saved_geo = None
        if self.widget_id:
            for w in config.get("widgets", []):
                if w.get("id") == self.widget_id:
                    saved_geo = w.get("geometry", {})
                    self.on_top = w.get("on_top", True)
                    break
        w = (saved_geo or {}).get("w", default_w) or default_w
        h = (saved_geo or {}).get("h", default_h) or default_h
        self.resize(int(w), int(h))

        # 根据 on_top 状态修正窗口标志（_init_ui 默认置顶，需按配置调整）
        if not self.on_top:
            flags = self.windowFlags()
            flags &= ~Qt.WindowType.WindowStaysOnTopHint
            self.setWindowFlags(flags)

        # 等操作系统/Qt 完成布局后再恢复位置（防抖），不直接用绝对像素 setGeometry
        self._schedule_restore(120)

    # ── 多显示器：硬件唯一标识 + 相对比例 + 防抖恢复 + 原生定位 ──
    def _schedule_restore(self, delay_ms: int = 800):
        """防抖延迟重新定位（等 OS 完成多屏布局后执行）。"""
        try:
            self._restore_timer.start(max(0, int(delay_ms)))
        except Exception:
            self._restore_geometry()

    def _read_saved_geometry(self) -> dict:
        try:
            config = load_config()
        except Exception:
            return {}
        for w in config.get("widgets", []):
            if w.get("id") == self.widget_id:
                return w.get("geometry", {}) or {}
        return {}

    def _restore_geometry(self):
        """按唯一标识找目标显示器当前工作区，乘以 relX/relY 还原绝对坐标，原生定位。"""
        saved = self._read_saved_geometry()
        if not saved:
            return
        app = QApplication.instance()
        screen = find_screen(app, saved)
        if screen is not None:
            avail = screen.availableGeometry()
        else:
            avail = self.geometry()

        try:
            w = int(saved.get("w", 260) or 260)
            h = int(saved.get("h", 150) or 150)
        except (TypeError, ValueError):
            w, h = 260, 150
        if w <= 0: w = 260
        if h <= 0: h = 150
        w = max(self.MIN_WINDOW_WIDTH, w)
        h = max(self.MIN_WINDOW_HEIGHT, h)

        if saved.get("relX") is not None and saved.get("relY") is not None:
            try:
                rel_x = float(saved.get("relX", 0.0))
                rel_y = float(saved.get("relY", 0.0))
            except (TypeError, ValueError):
                rel_x = 0.0; rel_y = 0.0
            x = avail.x() + rel_x * max(1, avail.width())
            y = avail.y() + rel_y * max(1, avail.height())
        else:
            # 旧数据回退：绝对像素
            x = saved.get("x", avail.x())
            y = saved.get("y", avail.y())
            try:
                x = float(x); y = float(y)
            except (TypeError, ValueError):
                x = avail.x(); y = avail.y()

        # 防止恢复到所有屏幕外：贴边吸附 + 边界钳制；窗口过大时贴左/上
        x, y = self._constrained_position(int(round(x)), int(round(y)), w, h)

        # 原生 API 定位，绕过系统边界自动吸附/钳制（不走 SetBounds 类钳制）
        # 恢复期间不回写几何，避免跨屏 DPI 瞬间被 re-save 成错误屏幕
        self._restoring = True
        try:
            native_move_to(self, x, y, w, h)
        finally:
            self._restoring = False

    def _connect_screen_signals(self):
        app = QApplication.instance()
        if app is None:
            return
        def _cb(*_args):
            self._schedule_restore(1500)
        for sig_name in ("screenAdded", "screenRemoved", "primaryScreenChanged"):
            sig = getattr(app, sig_name, None)
            if sig is not None:
                try: sig.connect(_cb)
                except Exception: pass
        for screen in app.screens():
            for sig_name in (
                "geometryChanged", "availableGeometryChanged", "virtualGeometryChanged",
                "logicalDotsPerInchChanged", "physicalDotsPerInchChanged",
            ):
                sig = getattr(screen, sig_name, None)
                if sig is not None:
                    try: sig.connect(_cb)
                    except Exception: pass

    def _install_display_filter(self):
        app = QApplication.instance()
        if app is None:
            return
        # 拦截系统消息（休眠唤醒/显示器变化/DPI/会话）+ 防抖
        self._display_filter = DisplayChangeFilter(self).install(app)

    def _save_geometry(self):
        if self._restoring:
            return
        config = load_config()
        widgets = config.get("widgets", [])

        app = QApplication.instance()
        screen = self.screen() or (app.primaryScreen() if app is not None else None)
        if screen is not None:
            avail = screen.availableGeometry()
            screen_name = screen.name()
            screen_serial = screen.serialNumber()
            screen_key_str = screen_key(screen)
            ratio = screen.devicePixelRatio()
        else:
            avail = self.geometry(); screen_name = ""; screen_serial = ""; screen_key_str = ""; ratio = 1.0

        gx = self.x(); gy = self.y()
        w = max(self.MIN_WINDOW_WIDTH, int(self.width()))
        h = max(self.MIN_WINDOW_HEIGHT, int(self.height()))
        avail_w = max(1, avail.width()); avail_h = max(1, avail.height())

        # 保存“相对比例坐标”，而非绝对像素；并记录硬件唯一标识 + 当前工作区
        geo = {
            # 兼容旧字段
            "x": gx, "y": gy, "w": w, "h": h,
            # 多屏防漂移
            "relX": (gx - avail.x()) / avail_w,
            "relY": (gy - avail.y()) / avail_h,
            "screen": screen_key_str,
            "screen_name": screen_name,
            "screen_serial": screen_serial,
            "workArea": {"x": avail.x(), "y": avail.y(), "w": avail.width(), "h": avail.height()},
            "ratio": ratio,
        }

        found = False
        for wd in widgets:
            if wd.get("id") == self.widget_id:
                wd["geometry"] = geo
                wd["on_top"] = self.on_top
                found = True
                break

        if not found:
            widgets.append(
                {
                    "id": self.widget_id,
                    "base": self.base_currency,
                    "target": self.target_currency,
                    "geometry": geo,
                    "on_top": self.on_top,
                }
            )

        config["widgets"] = widgets
        save_config(config)

    def _start_refresh(self):
        self._populate_currency_combos()
        self._update_currency_info()
        self._schedule_refresh()
        interval = (
            load_config().get("global", {}).get("refresh_interval_sec", 60) * 1000
        )
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._schedule_refresh)
        self.timer.start(interval)

    def _schedule_refresh(self):
        from PySide6.QtCore import QTimer

        QTimer.singleShot(0, self._do_refresh)

    def _do_refresh(self):
        data = self.rate_fetcher.fetch(self.base_currency, self.target_currency)

        if data:
            rate = data.get("rate")
            prev_rate = data.get("prev_rate", rate if rate is not None else 0)

            if rate:
                self.rate_display.set_rate(rate)
                self.converter_input.set_rate(rate)

                change_info = calculate_change(rate, prev_rate)
                self.change_display.set_change(
                    change_info["change"], change_info["change_pct"]
                )

                self._update_currency_info()

    def _create_context_menu(self):
        from PySide6.QtWidgets import QMenu

        self.context_menu = QMenu(self)

        self.action_on_top = self.context_menu.addAction("📌 窗口置顶")
        self.action_on_top.triggered.connect(self._toggle_on_top)
        self._update_on_top_menu_text()

        action_settings = self.context_menu.addAction("⚙️ 设置")
        action_settings.triggered.connect(self.signal_open_settings.emit)

        self.context_menu.addSeparator()

        action_about = self.context_menu.addAction("📋 关于")
        action_about.triggered.connect(self._show_about)

        action_quit = self.context_menu.addAction("❌ 退出")
        action_quit.triggered.connect(self.signal_close.emit)

        self._apply_context_menu_style()

    def _update_on_top_menu_text(self):
        """根据当前置顶状态更新菜单文字"""
        if not hasattr(self, 'action_on_top'):
            return
        if self.on_top:
            self.action_on_top.setText("📌 取消置顶")
        else:
            self.action_on_top.setText("📌 置顶窗口")

    def _toggle_on_top(self):
        self.on_top = not self.on_top
        if self.on_top:
            self.setWindowFlags(self.windowFlags() | Qt.WindowType.WindowStaysOnTopHint)
        else:
            self.setWindowFlags(
                self.windowFlags() & ~Qt.WindowType.WindowStaysOnTopHint
            )
        self.show()
        self._save_geometry()
        self._update_on_top_menu_text()

    def _apply_context_menu_style(self):
        """按全局字体配置同步右键菜单样式。"""
        global_cfg = load_config().get("global", {})
        apply_menu_style(self.context_menu, global_cfg)

    def _show_about(self):
        show_about_dialog(
            self,
            "关于 ITGeeker Exchange Widget",
            f"ITGeeker Exchange Widget v{VERSION}\n\n"
            f"开发者: ITGeeker.net\n"
            f"https://www.itgeeker.net",
        )


    # ── 窗口可拖拽缩放 + 内容自适应 ───────────────────────────
    def set_window_resizable(self, enabled: bool):
        """启用/禁用右下角拖拽缩放把手。"""
        self._window_resizable = bool(enabled)
        self._apply_size_grip()

    def set_content_autofit(self, enabled: bool):
        """启用/禁用窗口内容自适应大小。"""
        self._apply_adaptive(bool(enabled))

    def _apply_adaptive(self, on: bool):
        self._content_autofit = bool(on)
        items = [
            self._rate_container,
            self.rate_display,
            self.change_display,
            self.converter_input,
            self.base_currency_combo,
            self.target_currency_combo,
        ]
        WIDGET_MAX = 16777215
        if on:
            for w in items:
                w.setMinimumSize(0, 0)
                w.setMaximumSize(WIDGET_MAX, WIDGET_MAX)
                w.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            self._rate_container.setMinimumHeight(0)
        else:
            self._rate_container.setMinimumHeight(68)
            self._rate_container.setMaximumHeight(WIDGET_MAX)
            self.rate_display.setMinimumHeight(18); self.rate_display.setFixedHeight(30)
            self.change_display.setMinimumHeight(14); self.change_display.setFixedHeight(16)
            self.base_currency_combo.setFixedHeight(18)
            self.target_currency_combo.setFixedHeight(18)
            self.converter_input.setMinimumHeight(20); self.converter_input.setFixedHeight(22)

    # ── 窗口贴边吸附 + 防止拖出所有屏幕边界 ──────────────────
    SNAP_MARGIN = 8  # 贴边吸附阈值(px)
    MIN_WINDOW_WIDTH = 320
    MIN_WINDOW_HEIGHT = 160

    def _screens_bounds(self, work_area: bool = True) -> QRect:
        """所有屏幕边界（合并工作区/屏幕矩形为外包框）。"""
        app = QApplication.instance()
        rect = QRect()
        screens = app.screens() if app is not None else []
        for screen in screens:
            r = screen.availableGeometry() if work_area else screen.geometry()
            rect = QRect(r) if rect.isNull() else rect.united(r)
        if rect.isNull():
            rect = QRect(0, 0, self.width(), self.height())
        return rect

    def _apply_snap(self, x: int, y: int, w: int, h: int):
        """贴边吸附：靠近任一屏幕工作区边缘时对齐。"""
        app = QApplication.instance()
        screens = app.screens() if app is not None else []
        m = self.SNAP_MARGIN
        for screen in screens:
            a = screen.availableGeometry()
            # 左
            if abs(x - a.left()) <= m: x = a.left()
            # 右（窗口右边缘对齐屏幕右边缘）
            if abs((x + w - 1) - a.right()) <= m: x = a.right() - w + 1
            # 上
            if abs(y - a.top()) <= m: y = a.top()
            # 下（窗口下边缘对齐屏幕下边缘）
            if abs((y + h - 1) - a.bottom()) <= m: y = a.bottom() - h + 1
        return x, y

    def _clamp_to_screens(self, x: int, y: int, w: int, h: int):
        """防止拖出所有屏幕边界：限制在所有屏幕工作区外包框内。"""
        bounds = self._screens_bounds(work_area=True)
        # 窗口比边界还大时贴左/上
        if w >= bounds.width():
            x = bounds.left()
        else:
            if x < bounds.left(): x = bounds.left()
            if x + w - 1 > bounds.right(): x = bounds.right() - w + 1
        if h >= bounds.height():
            y = bounds.top()
        else:
            if y < bounds.top(): y = bounds.top()
            if y + h - 1 > bounds.bottom(): y = bounds.bottom() - h + 1
        return x, y

    def _constrained_position(self, x: int, y: int, w: int, h: int):
        """贴边吸附 + 边界钳制。"""
        x, y = self._apply_snap(int(x), int(y), int(w), int(h))
        x, y = self._clamp_to_screens(int(x), int(y), int(w), int(h))
        return x, y

    def _bounce_back(self):
        """拖到屏幕边界外后自动弹回：重新钳制并原生定位。"""
        g = self.geometry()
        nx, ny = self._constrained_position(g.x(), g.y(), g.width(), g.height())
        if (nx, ny) != (g.x(), g.y()):
            native_move_to(self, nx, ny, g.width(), g.height())

    def _apply_size_grip(self):
        """创建/显示右下角 QSizeGrip（无边框窗口的原生拖拽缩放把手）。"""
        if self.size_grip is None:
            self.size_grip = QSizeGrip(self)
            self.size_grip.resize(16, 16)
        self.size_grip.setVisible(bool(self._window_resizable))
        self.size_grip.raise_()
        self.size_grip.move(max(0, self.width() - 16), max(0, self.height() - 16))

    def mousePressEvent(self, event: QMouseEvent):
        # 无边框窗口：左键拖动移动，右键菜单（缩放交给右下角 QSizeGrip）
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = (
                event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            )
            event.accept()
        elif event.button() == Qt.MouseButton.RightButton:
            self._apply_context_menu_style()
            self.context_menu.exec(event.globalPosition().toPoint())

    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() & Qt.MouseButton.LeftButton:
            target = event.globalPosition().toPoint() - self._drag_pos
            x, y = self._constrained_position(target.x(), target.y(), self.width(), self.height())
            self.move(x, y)
            event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent):
        self._bounce_back()
        self._save_geometry()

    def resizeEvent(self, event):
        """窗口大小变化：保存几何 + 把缩放把手钉在右下角；禁止缩到不可见的极小尺寸。"""
        super().resizeEvent(event)
        if self.isVisible() and not self._restoring:
            cur_w = self.width(); cur_h = self.height()
            if cur_w < self.MIN_WINDOW_WIDTH or cur_h < self.MIN_WINDOW_HEIGHT:
                self.resize(max(self.MIN_WINDOW_WIDTH, cur_w), max(self.MIN_WINDOW_HEIGHT, cur_h))
                return
        if self.size_grip is not None:
            self.size_grip.move(max(0, self.width() - 16), max(0, self.height() - 16))
            self.size_grip.raise_()
        if self.isVisible():
            self._save_geometry()

    def closeEvent(self, event):
        # 正常关闭时只停计时器；位置保存由 mouseReleaseEvent/_toggle_on_top 负责
        # App 层的 _close_window 会在 config 中把该窗口标记为 closed=True
        self.timer.stop()
        super().closeEvent(event)

    def _on_currency_changed(self, currency_type: str):
        if currency_type == "base":
            new_currency = self.base_currency_combo.currentData()
            if new_currency and new_currency != self.base_currency:
                self.base_currency = new_currency
        else:
            new_currency = self.target_currency_combo.currentData()
            if new_currency and new_currency != self.target_currency:
                self.target_currency = new_currency

        # 更新窗口标题
        self._update_window_title()
        self._update_currency_info()
        self._schedule_refresh()

    def set_font_size(self, size: int):
        # 与全局样式一致：字号约束 8~32，主汇率至少 18px 且按 2 倍放大
        px = max(18, resolve_font_size({"font_size": size}) * 2)
        self.setStyleSheet(
            self.styleSheet()
            + f"""
            QLabel#rate_label {{
                font-size: {px}px;
            }}
        """
        )

    def set_background_opacity(self, opacity: float):
        import re

        # 夹取 30%~100%（与设置范围一致），转换为 0~255 alpha
        try:
            value = max(0.3, min(1.0, float(opacity)))
        except (TypeError, ValueError):
            value = 0.9
        self.opacity = value
        alpha = int(round(value * 255))
        ss = self.styleSheet()
        pattern = r"rgba\(30, 30, 30, \d+\)"
        if re.search(pattern, ss):
            ss = re.sub(pattern, f"rgba(30, 30, 30, {alpha})", ss)
        else:
            # 兜底：注入 widget_container 背景
            ss = ss + f"\nQWidget#widget_container {{ background-color: rgba(30, 30, 30, {alpha}); }}"
        self.setStyleSheet(ss)
