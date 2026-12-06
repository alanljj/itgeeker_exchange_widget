from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Qt


class RateDisplay(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("rate_label")
        self.setAlignment(Qt.AlignCenter)
        self.setText("---")
        self._apply_style()

    def _apply_style(self):
        self.setStyleSheet("""
            QLabel#rate_label {
                color: #FFFFFF;
                background-color: transparent;
                padding: 2px 0px;
                margin: 0px;
            }
        """)
        self.setContentsMargins(0, 0, 0, 0)
        self.setMinimumHeight(18)

    def set_rate(self, rate: float):
        self.setText(f"{rate:.4f}")

    def set_currency_symbols(self, base_symbol: str, target_symbol: str):
        self.setText(f"{target_symbol} ---")
