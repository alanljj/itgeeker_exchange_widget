DARK_STYLE = """
QWidget {
    color: #E0E0E0;
    background-color: transparent;
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
}

QMainWindow, QDialog {
    background-color: #1E1E1E;
}

QFrame {
    background-color: #2D2D2D;
    border: 1px solid #3D3D3D;
    border-radius: 8px;
}

QLabel {
    background-color: transparent;
    color: #E0E0E0;
}

QLabel#title_label {
    font-size: 14px;
    font-weight: bold;
}

QLabel#rate_label {
    font-size: 28px;
    font-weight: bold;
    color: #FFFFFF;
}

QLabel#change_positive {
    color: #FF4444;
}

QLabel#change_negative {
    color: #00CC00;
}

QLineEdit {
    background-color: #3D3D3D;
    border: 1px solid #4D4D4D;
    border-radius: 4px;
    padding: 4px 8px;
    color: #FFFFFF;
}

QLineEdit:focus {
    border: 1px solid #0078D4;
}

QPushButton {
    background-color: #0078D4;
    border: none;
    border-radius: 4px;
    padding: 6px 12px;
    color: #FFFFFF;
}

QPushButton:hover {
    background-color: #1084D8;
}

QPushButton:pressed {
    background-color: #006CBD;
}

QPushButton#close_button {
    background-color: transparent;
    border: none;
    color: #808080;
    font-size: 16px;
    padding: 0;
}

QPushButton#close_button:hover {
    color: #FF4444;
}

QComboBox {
    background-color: #3D3D3D;
    border: 1px solid #4D4D4D;
    border-radius: 4px;
    padding: 4px 8px;
    color: #FFFFFF;
}

QComboBox::drop-down {
    border: none;
}

QComboBox::down-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 6px solid #808080;
}

QSlider::groove:horizontal {
    background: #3D3D3D;
    height: 4px;
    border-radius: 2px;
}

QSlider::handle:horizontal {
    background: #0078D4;
    width: 14px;
    margin: -5px 0;
    border-radius: 7px;
}

QSlider::add-page:horizontal {
    background: #0078D4;
}

QSlider::sub-page:horizontal {
    background: #3D3D3D;
}

QTabWidget::pane {
    border: 1px solid #3D3D3D;
    background-color: #2D2D2D;
}

QTabBar::tab {
    background-color: #2D2D2D;
    color: #808080;
    padding: 8px 16px;
    border: 1px solid #3D3D3D;
    border-bottom: none;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
}

QTabBar::tab:selected {
    background-color: #3D3D3D;
    color: #FFFFFF;
}

QCheckBox {
    color: #E0E0E0;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #4D4D4D;
    border-radius: 3px;
    background-color: #3D3D3D;
}

QCheckBox::indicator:checked {
    background-color: #0078D4;
    border: 1px solid #0078D4;
}

QScrollArea {
    border: none;
}

QMenu {
    background-color: #2D2D2D;
    border: 1px solid #3D3D3D;
    border-radius: 4px;
    padding: 4px;
}

QMenu::item {
    padding: 6px 24px 6px 12px;
    border-radius: 2px;
}

QMenu::item:selected {
    background-color: #0078D4;
}

QMenu::separator {
    height: 1px;
    background-color: #3D3D3D;
    margin: 4px 0;
}

/* 窗口管理列表行 */
QFrame#window_row {
    background-color: #2D2D2D;
    border: 1px solid #3D3D3D;
    border-radius: 6px;
}

QFrame#window_row_closed {
    background-color: #252525;
    border: 1px solid #2A2A2A;
    border-radius: 6px;
}

QLabel#status_open {
    color: #4CAF50;
    font-size: 12px;
}

QLabel#status_closed {
    color: #808080;
    font-size: 12px;
}

QPushButton#btn_close_window {
    background-color: #5A3030;
    color: #FF8080;
}

QPushButton#btn_close_window:hover {
    background-color: #6E3535;
}

QPushButton#btn_reopen_window {
    background-color: #1A4A2A;
    color: #6FCF97;
}

QPushButton#btn_reopen_window:hover {
    background-color: #1E5530;
}

QPushButton#btn_delete_window {
    background-color: #4A2020;
    color: #FF6666;
    font-size: 12px;
    padding: 2px 4px;
}

QPushButton#btn_delete_window:hover {
    background-color: #5A2828;
}

QCheckBox#keep_open_check {
    font-size: 11px;
    color: #B0B0B0;
    spacing: 4px;
}

QCheckBox#keep_open_check::indicator {
    width: 14px;
    height: 14px;
    border: 1px solid #4D4D4D;
    border-radius: 3px;
    background-color: #3D3D3D;
}

QCheckBox#keep_open_check::indicator:checked {
    background-color: #0078D4;
    border: 1px solid #0078D4;
}
"""


def get_stylesheet(theme: str = "dark") -> str:
    return DARK_STYLE
