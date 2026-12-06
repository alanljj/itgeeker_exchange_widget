from PySide6.QtWidgets import QApplication, QMenu, QMessageBox
from PySide6.QtGui import QFont

from core.config import (
    resolve_font_size,
    resolve_font_weight,
    resolve_emphasized_font_weight,
)

APP_FONT_FAMILY = "Microsoft YaHei"
APP_CSS_FONT_FAMILY = '"Segoe UI", "Microsoft YaHei", sans-serif'


def create_font(size_px: int, weight: int = 400) -> QFont:
    """创建统一字族、像素大小与字重的 QFont。"""
    font = QFont()
    font.setFamily(APP_FONT_FAMILY)
    font.setPixelSize(max(6, int(size_px)))
    font.setWeight(QFont.Weight(max(100, min(900, int(weight)))))
    return font


def apply_app_font(global_cfg: dict | None = None) -> QFont:
    """将全局配置中的字体大小和粗细同步到 QApplication。"""
    cfg = global_cfg or {}
    size_px = resolve_font_size(cfg)
    weight = resolve_font_weight(cfg.get("font_weight", "normal"))
    font = create_font(size_px, weight)
    app = QApplication.instance()
    if app is not None:
        app.setFont(font)
    return font


def build_menu_stylesheet(global_cfg: dict | None = None) -> str:
    """生成与全局字体配置一致的右键菜单/托盘菜单样式表。"""
    cfg = global_cfg or {}
    fs = resolve_font_size(cfg)
    fw = resolve_font_weight(cfg.get("font_weight", "normal"))
    v_pad = max(4, round(fs * 0.4))
    h_pad = max(12, round(fs * 1.2))
    return f"""
        QMenu {{
            background-color: #2D2D2D;
            color: #E0E0E0;
            border: 1px solid #3D3D3D;
            border-radius: 6px;
            padding: 4px;
            font-family: {APP_CSS_FONT_FAMILY};
            font-size: {fs}px;
            font-weight: {fw};
        }}
        QMenu::item {{
            padding: {v_pad}px {h_pad}px;
            border-radius: 4px;
            font-family: {APP_CSS_FONT_FAMILY};
            font-size: {fs}px;
            font-weight: {fw};
        }}
        QMenu::item:selected {{
            background-color: #0078D4;
            color: #FFFFFF;
        }}
        QMenu::item:disabled {{
            color: #808080;
        }}
        QMenu::separator {{
            height: 1px;
            background-color: #3D3D3D;
            margin: 4px 6px;
        }}
    """


def apply_menu_style(menu: QMenu, global_cfg: dict | None = None) -> None:
    """将全局字体与样式表同步应用到 QMenu（含子菜单）。"""
    if menu is None:
        return
    cfg = global_cfg or {}
    fs = resolve_font_size(cfg)
    fw = resolve_font_weight(cfg.get("font_weight", "normal"))
    font = create_font(fs, fw)
    menu.setFont(font)
    menu.setStyleSheet(build_menu_stylesheet(cfg))
    for action in menu.actions():
        sub = action.menu()
        if sub is not None:
            apply_menu_style(sub, cfg)


def build_messagebox_stylesheet(global_cfg: dict | None = None) -> str:
    """生成与全局配置字体一致的深色弹窗样式表。"""
    cfg = global_cfg or {}
    fs = resolve_font_size(cfg)
    fw = resolve_font_weight(cfg.get("font_weight", "normal"))
    bw = resolve_emphasized_font_weight(cfg.get("font_weight", "normal"))
    btn_v_pad = max(5, round(fs * 0.38))
    btn_h_pad = max(14, round(fs * 1.1))
    return f"""
        QMessageBox {{
            background-color: #1E1E1E;
            color: #E0E0E0;
            font-family: {APP_CSS_FONT_FAMILY};
            font-size: {fs}px;
            font-weight: {fw};
        }}
        QMessageBox QLabel {{
            color: #E0E0E0;
            background-color: transparent;
            font-family: {APP_CSS_FONT_FAMILY};
            font-size: {fs}px;
            font-weight: {fw};
        }}
        QMessageBox QPushButton {{
            background-color: #0078D4;
            color: #FFFFFF;
            border: none;
            border-radius: 4px;
            padding: {btn_v_pad}px {btn_h_pad}px;
            min-width: {max(64, round(fs * 4.5))}px;
            font-family: {APP_CSS_FONT_FAMILY};
            font-size: {fs}px;
            font-weight: {bw};
        }}
        QMessageBox QPushButton:hover {{
            background-color: #1084D8;
        }}
        QMessageBox QPushButton:pressed {{
            background-color: #006CBD;
        }}
    """


def show_styled_message(
    parent,
    title: str,
    text: str,
    icon: QMessageBox.Icon = QMessageBox.Icon.Information,
    buttons: QMessageBox.StandardButton = QMessageBox.StandardButton.Ok,
    default_button: QMessageBox.StandardButton = QMessageBox.StandardButton.Ok,
    global_cfg: dict | None = None,
) -> QMessageBox.StandardButton:
    """显示字体大小与粗细均与全局设置一致的消息弹窗。"""
    if global_cfg is None:
        from core.config import load_config
        global_cfg = load_config().get("global", {})

    fs = resolve_font_size(global_cfg)
    fw = resolve_font_weight(global_cfg.get("font_weight", "normal"))

    box = QMessageBox(parent)
    box.setIcon(icon)
    box.setWindowTitle(title)
    box.setText(text)
    box.setStandardButtons(buttons)
    box.setDefaultButton(default_button)
    box.setFont(create_font(fs, fw))
    box.setStyleSheet(build_messagebox_stylesheet(global_cfg))
    result = box.exec()
    return QMessageBox.StandardButton(result)


def show_about_dialog(parent, title: str, text: str, global_cfg: dict | None = None) -> None:
    """显示字体大小与粗细均与全局设置一致的关于弹窗。"""
    show_styled_message(
        parent,
        title=title,
        text=text,
        icon=QMessageBox.Icon.Information,
        buttons=QMessageBox.StandardButton.Ok,
        default_button=QMessageBox.StandardButton.Ok,
        global_cfg=global_cfg,
    )


def get_stylesheet(theme: str = "dark", global_cfg: dict | None = None) -> str:
    cfg = global_cfg or {}
    fs = resolve_font_size(cfg)
    fw = resolve_font_weight(cfg.get("font_weight", "normal"))
    bw = resolve_emphasized_font_weight(cfg.get("font_weight", "normal"))
    ctrl_v_pad = max(4, round(fs * 0.3))
    ctrl_h_pad = max(8, round(fs * 0.6))
    tab_v_pad = max(6, round(fs * 0.5))
    tab_h_pad = max(12, round(fs * 1.0))
    menu_v_pad = max(4, round(fs * 0.4))
    menu_h_pad = max(12, round(fs * 1.2))
    indicator_sz = max(14, round(fs * 1.05))

    return f"""
QWidget {{
    color: #E0E0E0;
    background-color: transparent;
    font-family: {APP_CSS_FONT_FAMILY};
    font-size: {fs}px;
    font-weight: {fw};
}}

QMainWindow, QDialog {{
    background-color: #1E1E1E;
    font-size: {fs}px;
    font-weight: {fw};
}}

QFrame {{
    background-color: #2D2D2D;
    border: 1px solid #3D3D3D;
    border-radius: 8px;
}}

QLabel {{
    background-color: transparent;
    color: #E0E0E0;
    font-size: {fs}px;
    font-weight: {fw};
}}

QLabel#title_label, QLabel#section_title {{
    font-size: {fs}px;
    font-weight: {bw};
}}

QLabel#rate_label {{
    font-size: {max(18, fs * 2)}px;
    font-weight: {bw};
    color: #FFFFFF;
}}

QLabel#change_positive {{
    color: #FF4444;
}}

QLabel#change_negative {{
    color: #00CC00;
}}

QLineEdit {{
    background-color: #3D3D3D;
    border: 1px solid #4D4D4D;
    border-radius: 4px;
    padding: {ctrl_v_pad}px {ctrl_h_pad}px;
    color: #FFFFFF;
    font-size: {fs}px;
    font-weight: {fw};
}}

QLineEdit:focus {{
    border: 1px solid #0078D4;
}}

QPushButton {{
    background-color: #0078D4;
    border: none;
    border-radius: 4px;
    padding: {ctrl_v_pad}px {ctrl_h_pad + 4}px;
    color: #FFFFFF;
    font-size: {fs}px;
    font-weight: {bw};
}}

QPushButton:hover {{
    background-color: #1084D8;
}}

QPushButton:pressed {{
    background-color: #006CBD;
}}

QPushButton#close_button {{
    background-color: transparent;
    border: none;
    color: #808080;
    font-size: {fs}px;
    padding: 0;
}}

QPushButton#close_button:hover {{
    color: #FF4444;
}}

QComboBox {{
    background-color: #3D3D3D;
    border: 1px solid #4D4D4D;
    border-radius: 4px;
    padding: {ctrl_v_pad}px {ctrl_h_pad}px;
    color: #FFFFFF;
    font-size: {fs}px;
    font-weight: {fw};
}}

QComboBox::drop-down {{
    border: none;
}}

QComboBox::down-arrow {{
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 6px solid #808080;
}}

QComboBox QAbstractItemView {{
    background-color: #2D2D2D;
    color: #FFFFFF;
    selection-background-color: #0078D4;
    border: 1px solid #3D3D3D;
    font-size: {fs}px;
    font-weight: {fw};
}}

QSlider::groove:horizontal {{
    background: #3D3D3D;
    height: 4px;
    border-radius: 2px;
}}

QSlider::handle:horizontal {{
    background: #0078D4;
    width: 14px;
    margin: -5px 0;
    border-radius: 7px;
}}

QSlider::add-page:horizontal {{
    background: #0078D4;
}}

QSlider::sub-page:horizontal {{
    background: #3D3D3D;
}}

QTabWidget::pane {{
    border: 1px solid #3D3D3D;
    background-color: #2D2D2D;
}}

QTabBar::tab {{
    background-color: #2D2D2D;
    color: #808080;
    padding: {tab_v_pad}px {tab_h_pad}px;
    border: 1px solid #3D3D3D;
    border-bottom: none;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    font-size: {fs}px;
    font-weight: {fw};
}}

QTabBar::tab:selected {{
    background-color: #3D3D3D;
    color: #FFFFFF;
    font-weight: {bw};
}}

QCheckBox {{
    color: #E0E0E0;
    font-size: {fs}px;
    font-weight: {fw};
}}

QCheckBox::indicator {{
    width: {indicator_sz}px;
    height: {indicator_sz}px;
    border: 1px solid #4D4D4D;
    border-radius: 3px;
    background-color: #3D3D3D;
}}

QCheckBox::indicator:checked {{
    background-color: #0078D4;
    border: 1px solid #0078D4;
}}

QScrollArea {{
    border: none;
}}

QMenu {{
    background-color: #2D2D2D;
    color: #E0E0E0;
    border: 1px solid #3D3D3D;
    border-radius: 6px;
    padding: 4px;
    font-size: {fs}px;
    font-weight: {fw};
}}

QMenu::item {{
    padding: {menu_v_pad}px {menu_h_pad}px;
    border-radius: 4px;
    font-size: {fs}px;
    font-weight: {fw};
}}

QMenu::item:selected {{
    background-color: #0078D4;
    color: #FFFFFF;
}}

QMenu::separator {{
    height: 1px;
    background-color: #3D3D3D;
    margin: 4px 6px;
}}

QMessageBox {{
    background-color: #1E1E1E;
    color: #E0E0E0;
    font-size: {fs}px;
    font-weight: {fw};
}}

QMessageBox QLabel {{
    color: #E0E0E0;
    font-size: {fs}px;
    font-weight: {fw};
}}

QMessageBox QPushButton {{
    font-size: {fs}px;
    font-weight: {bw};
}}

/* 窗口管理列表行 */
QFrame#window_row {{
    background-color: #2D2D2D;
    border: 1px solid #3D3D3D;
    border-radius: 6px;
}}

QFrame#window_row_closed {{
    background-color: #252525;
    border: 1px solid #2A2A2A;
    border-radius: 6px;
}}

QLabel#status_open {{
    color: #4CAF50;
    font-size: {fs}px;
    font-weight: {fw};
}}

QLabel#status_closed {{
    color: #808080;
    font-size: {fs}px;
    font-weight: {fw};
}}

QPushButton#btn_close_window {{
    background-color: #5A3030;
    color: #FF8080;
    font-size: {fs}px;
    font-weight: {bw};
}}

QPushButton#btn_close_window:hover {{
    background-color: #6E3535;
}}

QPushButton#btn_reopen_window {{
    background-color: #1A4A2A;
    color: #6FCF97;
    font-size: {fs}px;
    font-weight: {bw};
}}

QPushButton#btn_reopen_window:hover {{
    background-color: #1E5530;
}}

QPushButton#btn_delete_window {{
    background-color: #4A2020;
    color: #FF6666;
    font-size: {fs}px;
    font-weight: {bw};
    padding: 2px 6px;
}}

QPushButton#btn_delete_window:hover {{
    background-color: #5A2828;
}}

QCheckBox#keep_open_check {{
    font-size: {fs}px;
    font-weight: {fw};
    color: #B0B0B0;
    spacing: 4px;
}}

QCheckBox#keep_open_check::indicator {{
    width: {indicator_sz}px;
    height: {indicator_sz}px;
    border: 1px solid #4D4D4D;
    border-radius: 3px;
    background-color: #3D3D3D;
}}

QCheckBox#keep_open_check::indicator:checked {{
    background-color: #0078D4;
    border: 1px solid #0078D4;
}}
"""
