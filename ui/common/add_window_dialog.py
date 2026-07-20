"""
新增窗口对话框 - 使用下拉菜单选择货币
"""
import os
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QPushButton,
    QFrame,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPixmap

from core.currency_manager import CurrencyManager


def _load_flag_pixmap(currency_code: str, width: int = 24, height: int = 16) -> QPixmap:
    flag_file = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
        "flags",
        f"{currency_code.lower()}.png",
    )
    pixmap = QPixmap(flag_file)
    if pixmap.isNull():
        return QPixmap()
    return pixmap.scaled(
        width,
        height,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )


class AddWindowDialog(QDialog):
    """新增汇率窗口对话框，提供货币下拉选择"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("新增汇率窗口")
        self.setFixedSize(360, 220)
        self.setWindowFlags(
            Qt.WindowType.Dialog | Qt.WindowType.WindowCloseButtonHint
        )

        self.currency_manager = CurrencyManager()
        self._selected_base = "USD"
        self._selected_target = "CNY"

        self._init_ui()
        self._apply_style()
        self._populate_combos()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # 标题
        title = QLabel("➕ 新增汇率监控窗口")
        title.setObjectName("dialog_title")
        layout.addWidget(title)

        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setObjectName("separator")
        layout.addWidget(line)

        # 基准货币行
        base_row = QHBoxLayout()
        base_row.setSpacing(10)
        base_label = QLabel("基准货币：")
        base_label.setObjectName("field_label")
        base_label.setFixedWidth(80)
        self.base_combo = QComboBox()
        self.base_combo.setObjectName("currency_combo")
        self.base_combo.setFixedHeight(32)
        base_row.addWidget(base_label)
        base_row.addWidget(self.base_combo)
        layout.addLayout(base_row)

        # 目标货币行
        target_row = QHBoxLayout()
        target_row.setSpacing(10)
        target_label = QLabel("目标货币：")
        target_label.setObjectName("field_label")
        target_label.setFixedWidth(80)
        self.target_combo = QComboBox()
        self.target_combo.setObjectName("currency_combo")
        self.target_combo.setFixedHeight(32)
        target_row.addWidget(target_label)
        target_row.addWidget(self.target_combo)
        layout.addLayout(target_row)

        layout.addStretch()

        # 按钮行
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        btn_row.addStretch()

        self.btn_cancel = QPushButton("取消")
        self.btn_cancel.setObjectName("btn_cancel")
        self.btn_cancel.setFixedSize(80, 32)
        self.btn_cancel.clicked.connect(self.reject)

        self.btn_ok = QPushButton("✔ 确定")
        self.btn_ok.setObjectName("btn_ok")
        self.btn_ok.setFixedSize(90, 32)
        self.btn_ok.setDefault(True)
        self.btn_ok.clicked.connect(self._on_accept)

        btn_row.addWidget(self.btn_cancel)
        btn_row.addWidget(self.btn_ok)
        layout.addLayout(btn_row)

    def _populate_combos(self):
        currencies = self.currency_manager.get_enabled_currencies()

        for code, info in currencies.items():
            name = info.get("name", code)
            name_en = info.get("name_en", "")
            display_text = f"{code}  {name} / {name_en}"

            flag = info.get("flag", code.lower())
            flag_pixmap = _load_flag_pixmap(flag)
            if not flag_pixmap.isNull():
                icon = QIcon(flag_pixmap)
                self.base_combo.addItem(icon, display_text, code)
                self.target_combo.addItem(icon, display_text, code)
            else:
                self.base_combo.addItem(display_text, code)
                self.target_combo.addItem(display_text, code)

        # 默认选中 USD / CNY
        base_idx = self.base_combo.findData("USD")
        if base_idx >= 0:
            self.base_combo.setCurrentIndex(base_idx)

        target_idx = self.target_combo.findData("CNY")
        if target_idx >= 0:
            self.target_combo.setCurrentIndex(target_idx)

    def _on_accept(self):
        self._selected_base = self.base_combo.currentData() or "USD"
        self._selected_target = self.target_combo.currentData() or "CNY"
        self.accept()

    def get_currencies(self):
        """返回 (base, target) 元组"""
        return self._selected_base, self._selected_target

    def _apply_style(self):
        self.setStyleSheet(
            """
            QDialog {
                background-color: #1E1E1E;
            }
            QLabel#dialog_title {
                font-size: 14px;
                font-weight: bold;
                color: #FFFFFF;
                font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
            }
            QFrame#separator {
                color: #3D3D3D;
            }
            QLabel#field_label {
                font-size: 13px;
                color: #CCCCCC;
                font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
            }
            QComboBox#currency_combo {
                font-size: 13px;
                color: #FFFFFF;
                background-color: #2D2D2D;
                border: 1px solid #4D4D4D;
                border-radius: 6px;
                padding: 2px 8px 2px 8px;
                font-family: "Microsoft YaHei", "Segoe UI Emoji", sans-serif;
            }
            QComboBox#currency_combo:hover {
                border: 1px solid #0078D4;
            }
            QComboBox#currency_combo::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox#currency_combo::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 7px solid #808080;
            }
            QComboBox#currency_combo QAbstractItemView {
                background-color: #2D2D2D;
                color: #FFFFFF;
                selection-background-color: #0078D4;
                border: 1px solid #4D4D4D;
                outline: none;
                font-size: 13px;
            }
            QPushButton#btn_ok {
                background-color: #0078D4;
                color: #FFFFFF;
                border: none;
                border-radius: 6px;
                font-size: 13px;
                font-family: "Microsoft YaHei", sans-serif;
            }
            QPushButton#btn_ok:hover {
                background-color: #106EBE;
            }
            QPushButton#btn_ok:pressed {
                background-color: #005A9E;
            }
            QPushButton#btn_cancel {
                background-color: #3D3D3D;
                color: #CCCCCC;
                border: 1px solid #555555;
                border-radius: 6px;
                font-size: 13px;
                font-family: "Microsoft YaHei", sans-serif;
            }
            QPushButton#btn_cancel:hover {
                background-color: #4D4D4D;
                color: #FFFFFF;
            }
            """
        )
