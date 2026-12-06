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
                color: #808080;
                background-color: transparent;
                padding: 0px;
                margin: 0px;
            }
        """)
        self.setContentsMargins(0, 0, 0, 0)
        self.setMinimumHeight(14)

    def set_change(self, change: float, change_pct: float):
        # 字号/字重继承全局 app 样式表，仅切换涨跌颜色
        if change >= 0:
            color = "#FF4444"   # 红涨（中文习惯）
            prefix = "+"
        else:
            color = "#00CC00"   # 绿跌
            prefix = ""
        self.setStyleSheet(f"""
            QLabel {{
                color: {color};
                background-color: transparent;
                padding: 0px;
                margin: 0px;
            }}
        """)
        self.setText(f"{prefix}{change:.4f} ({prefix}{change_pct:.2f}%)")
