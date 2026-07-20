from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Qt


class ChangeDisplay(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignCenter)
        self.setText("+0.0000 (+0.00%)")
        self._apply_style()

    def _apply_style(self):
        self.setStyleSheet("""
            QLabel {
                font-size: 11px;
                color: #808080;
                background-color: transparent;
                padding: 0px;
                margin: 0px;
            }
        """)
        self.setContentsMargins(0, 0, 0, 0)
        self.setFixedHeight(16)

    def set_change(self, change: float, change_pct: float):
        if change >= 0:
            self.setStyleSheet("""
                QLabel {
                    font-size: 14px;
                    color: #FF4444;
                    background-color: transparent;
                    padding: 0px;
                    margin: 0px;
                }
            """)
            prefix = "+"
        else:
            self.setStyleSheet("""
                QLabel {
                    font-size: 14px;
                    color: #00CC00;
                    background-color: transparent;
                    padding: 0px;
                    margin: 0px;
                }
            """)
            prefix = ""

        self.setText(f"{prefix}{change:.4f} ({prefix}{change_pct:.2f}%)")
