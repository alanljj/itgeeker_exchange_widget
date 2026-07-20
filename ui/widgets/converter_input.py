from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QLabel, QFrame
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap, QIcon
import os


class ConverterInput(QFrame):
    signal_convert = Signal(float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.base_info = {"flag": "usd", "name": "美元", "symbol": "$"}
        self.target_info = {"flag": "cny", "name": "人民币", "symbol": "¥"}
        self.rate = 1.0
        self.base_flag_label = QLabel()
        self.target_flag_label = QLabel()
        self._init_ui()

    def _init_ui(self):
        self.setObjectName("converter_frame")
        self.setFixedHeight(22)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(2, 0, 2, 0)
        layout.setSpacing(0)

        self.input_edit = QLineEdit()
        self.input_edit.setPlaceholderText("金额")
        self.input_edit.setText("1")
        self.input_edit.textChanged.connect(self._on_text_changed)
        self.input_edit.setObjectName("converter_input")
        self.input_edit.setFixedHeight(18)

        self._update_base_label()

        self.result_label = QLabel()
        self.result_label.setObjectName("result_label")

        self.base_flag_label.setScaledContents(True)
        self.base_flag_label.setFixedSize(20, 14)
        self.target_flag_label.setScaledContents(True)
        self.target_flag_label.setFixedSize(20, 14)

        layout.addWidget(self.base_flag_label)
        layout.addWidget(self.input_edit)
        layout.addWidget(self.target_flag_label)
        layout.addWidget(self.result_label)

        self._apply_style()

    def _load_flag(self, currency_code: str) -> QPixmap:
        flag_file = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            "flags",
            f"{currency_code.lower()}.png",
        )
        pixmap = QPixmap(flag_file)
        if pixmap.isNull():
            return QPixmap()
        return pixmap.scaled(
            18,
            12,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

    def _update_base_label(self):
        pixmap = self._load_flag(self.base_info.get("flag", ""))
        if not pixmap.isNull():
            self.base_flag_label.setPixmap(pixmap)
            self.base_flag_label.setVisible(True)
        else:
            self.base_flag_label.setVisible(False)

    def _update_target_label(self):
        pixmap = self._load_flag(self.target_info.get("flag", ""))
        if not pixmap.isNull():
            self.target_flag_label.setPixmap(pixmap)
            self.target_flag_label.setVisible(True)
        else:
            self.target_flag_label.setVisible(False)

    def _apply_style(self):
        self.setStyleSheet("""
            QFrame#converter_frame {
                background-color: #2D2D2D;
                border: 1px solid #3D3D3D;
                border-radius: 8px;
            }
            QLineEdit#converter_input {
                background-color: #3D3D3D;
                border: none;
                border-radius: 2px;
                padding: 0px 4px;
                color: #FFFFFF;
                max-width: 80px;
                min-height: 18px;
                max-height: 20px;
                font-size: 14px;
            }
            QLineEdit#converter_input:focus {
                border: 1px solid #0078D4;
            }
            QLabel#result_label {
                color: #E0E0E0;
                font-size: 11px;
            }
        """)

    def _on_text_changed(self, text: str):
        try:
            amount = float(text) if text else 0
            result = amount * self.rate
            target_symbol = self.target_info.get("symbol", "¥")
            self.result_label.setText(f"= {target_symbol}{result:.4f}")
            self.signal_convert.emit(amount)
        except ValueError:
            pass

    def set_rate(self, rate: float):
        self.rate = rate
        self._on_text_changed(self.input_edit.text())

    def set_currency_info(self, base_info: dict, target_info: dict):
        self.base_info = base_info
        self.target_info = target_info
        self._update_base_label()
        self._update_target_label()
        self._on_text_changed(self.input_edit.text())

    def set_base_amount(self, amount: float):
        self.input_edit.setText(str(amount))
