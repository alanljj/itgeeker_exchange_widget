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
)
from PySide6.QtCore import QRect
from PySide6.QtCore import Qt, QTimer, Signal, QPoint
from PySide6.QtGui import QMouseEvent, QFont, QPixmap, QIcon

from ui.widgets.rate_display import RateDisplay
from ui.widgets.change_display import ChangeDisplay
from ui.widgets.converter_input import ConverterInput
from core.rate_fetcher import RateFetcher, calculate_change
from core.config import load_config, save_config, VERSION, resolve_font_size
from core.currency_manager import CurrencyManager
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
        self._resize_edge = 0
        self._resize_start_pos = QPoint()
        self._resize_start_geom = QRect()
        self._resize_margin = 6

        self._init_ui()
        self._load_geometry()
        self._start_refresh()
        self._create_context_menu()
        self.setMouseTracking(True)
        self.setMinimumSize(120, 80)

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
        # 恢复保存的位置与大小（不再固定宽度/高度）
        default_w = 260
        default_h = 150
        if self.widget_id:
            for w in config.get("widgets", []):
                if w.get("id") == self.widget_id:
                    geo = w.get("geometry", {})
                    self.setGeometry(
                        geo.get("x", 100),
                        geo.get("y", 100),
                        geo.get("w", default_w),
                        geo.get("h", default_h),
                    )
                    self.on_top = w.get("on_top", True)
                    break
        else:
            self.resize(default_w, default_h)

        # 根据 on_top 状态修正窗口标志（_init_ui 默认置顶，需按配置调整）
        if not self.on_top:
            flags = self.windowFlags()
            flags &= ~Qt.WindowType.WindowStaysOnTopHint
            self.setWindowFlags(flags)

    def _save_geometry(self):
        config = load_config()
        widgets = config.get("widgets", [])

        # 保存实际位置与大小
        geo = {"x": self.x(), "y": self.y(), "w": self.width(), "h": self.height()}

        found = False
        for w in widgets:
            if w.get("id") == self.widget_id:
                w["geometry"] = geo
                w["on_top"] = self.on_top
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
        """启用/禁用边缘拖拽缩放。"""
        self._window_resizable = bool(enabled)
        self._resize_edge = 0
        self.unsetCursor()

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

    def _edge_at(self, pos) -> int:
        """返回鼠标所在的缩放边/角（Qt.Edge 位掩码），无则 0。"""
        if not self._window_resizable:
            return 0
        x = pos.x(); y = pos.y(); w = self.width(); h = self.height(); m = self._resize_margin
        left = x <= m; right = x >= w - m; top = y <= m; bottom = y >= h - m
        edge = 0
        if left: edge |= Qt.Edge.LeftEdge.value
        if right: edge |= Qt.Edge.RightEdge.value
        if top: edge |= Qt.Edge.TopEdge.value
        if bottom: edge |= Qt.Edge.BottomEdge.value
        return edge

    def _cursor_for_edge(self, edge: int):
        left = bool(edge & Qt.Edge.LeftEdge.value); right = bool(edge & Qt.Edge.RightEdge.value)
        top = bool(edge & Qt.Edge.TopEdge.value); bottom = bool(edge & Qt.Edge.BottomEdge.value)
        if (left and top) or (right and bottom): return Qt.CursorShape.SizeFDiagCursor
        if (right and top) or (left and bottom): return Qt.CursorShape.SizeBDiagCursor
        if left or right: return Qt.CursorShape.SizeHorCursor
        if top or bottom: return Qt.CursorShape.SizeVerCursor
        return Qt.CursorShape.ArrowCursor

    def _do_resize(self, global_pos: QPoint):
        delta = global_pos - self._resize_start_pos
        g = self._resize_start_geom
        rect = QRect(g)
        e = self._resize_edge
        min_w = self.minimumWidth(); min_h = self.minimumHeight()
        if e & Qt.Edge.LeftEdge.value:
            new_left = g.left() + delta.x()
            if g.right() - new_left + 1 < min_w: new_left = g.right() - min_w + 1
            rect.setLeft(new_left)
        if e & Qt.Edge.RightEdge.value:
            new_right = g.right() + delta.x()
            if new_right - g.left() + 1 < min_w: new_right = g.left() + min_w - 1
            rect.setRight(new_right)
        if e & Qt.Edge.TopEdge.value:
            new_top = g.top() + delta.y()
            if g.bottom() - new_top + 1 < min_h: new_top = g.bottom() - min_h + 1
            rect.setTop(new_top)
        if e & Qt.Edge.BottomEdge.value:
            new_bottom = g.bottom() + delta.y()
            if new_bottom - g.top() + 1 < min_h: new_bottom = g.top() + min_h - 1
            rect.setBottom(new_bottom)
        self.setGeometry(rect)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            pos = self.mapFromGlobal(event.globalPosition().toPoint())
            edge = self._edge_at(pos)
            if edge:
                self._begin_resize(edge, event.globalPosition().toPoint())
                event.accept()
                return
            # 否则 → 拖动移动窗口
            self._drag_pos = (
                event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            )
            event.accept()
        elif event.button() == Qt.MouseButton.RightButton:
            self._apply_context_menu_style()
            self.context_menu.exec(event.globalPosition().toPoint())

    def _begin_resize(self, edge: int, global_pos: QPoint):
        """开始缩放：优先 Qt 原生 startSystemResize，不支持则手动 + 抓取鼠标。"""
        # 优先原生（Windows/macOS 系统级缩放，最稳）；原生接管后不再手动，且 resizeEvent 会存几何
        window = self.windowHandle()
        if window is not None and hasattr(window, "startSystemResize"):
            try:
                if window.startSystemResize(Qt.Edge(edge)):
                    return
            except (AttributeError, RuntimeError, TypeError, ValueError):
                pass

        # 手动缩放兜底
        self._resize_edge = edge
        self._resize_start_pos = global_pos
        self._resize_start_geom = self.geometry()
        try:
            self.grabMouse()
        except (RuntimeError, AttributeError):
            pass

    def mouseMoveEvent(self, event: QMouseEvent):
        if self._resize_edge and (event.buttons() & Qt.MouseButton.LeftButton):
            self._do_resize(event.globalPosition().toPoint())
            event.accept()
            return
        if (event.buttons() & Qt.MouseButton.LeftButton) and not self._resize_edge:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()
            return
        # 悬停时根据边缘切换缩放光标
        hover_pos = self.mapFromGlobal(event.globalPosition().toPoint())
        self.setCursor(Qt.CursorShape(self._cursor_for_edge(self._edge_at(hover_pos))))

    def mouseReleaseEvent(self, event: QMouseEvent):
        if self._resize_edge:
            self._end_resize()
            return
        self._save_geometry()

    def _end_resize(self):
        self._resize_edge = 0
        try:
            self.releaseMouse()
        except (RuntimeError, AttributeError):
            pass
        self.unsetCursor()
        self._save_geometry()

    def resizeEvent(self, event):
        """窗口大小变化时同步保存（含原生/手动缩放）。"""
        super().resizeEvent(event)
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
