from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QTabWidget,
    QWidget,
    QComboBox,
    QLabel,
    QSlider,
    QPushButton,
    QCheckBox,
    QFormLayout,
    QLineEdit,
    QScrollArea,
    QFrame,
    QMessageBox,
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QIcon, QPixmap

from core.config import (
    load_config,
    save_config,
    WORLD_CURRENCIES,
    FONT_WEIGHT_OPTIONS,
    resolve_font_weight_key,
)
from core.currency_manager import CurrencyManager
from ui.common.style import show_styled_message
import os


def _load_flag_pixmap(currency_code: str, width: int = 24, height: int = 16) -> QPixmap:
    flag_file = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "flags",
        f"{currency_code.lower()}.png",
    )
    pixmap = QPixmap(flag_file)
    if pixmap.isNull():
        return QPixmap()
    return pixmap.scaled(
        width, height,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )


class SettingsDialog(QDialog):
    signal_close_window = Signal(int)   # 关闭窗口 ID
    signal_reopen_window = Signal(int)  # 重新打开窗口 ID
    signal_delete_window = Signal(int)  # 删除窗口记录 ID

    def __init__(self, windows=None, parent=None):
        super().__init__(parent)
        self.currency_manager = CurrencyManager()
        self._windows = windows or []  # 保存窗口列表引用
        self.setWindowTitle("设置")
        self.resize(580, 440)
        self._init_ui()
        self._load_settings()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        tabs = QTabWidget()
        tabs.addTab(self._create_display_tab(), "⏱ 显示")
        tabs.addTab(self._create_appearance_tab(), "🎨 外观")
        tabs.addTab(self._create_currency_mgmt_tab(), "💰 货币管理")
        tabs.addTab(self._create_window_mgmt_tab(), "🪟 窗口管理")

        layout.addWidget(tabs)

        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.save_button = QPushButton("✔ 保存")
        self.save_button.setFixedSize(80, 30)
        self.save_button.clicked.connect(self._save_settings)

        self.cancel_button = QPushButton("取消")
        self.cancel_button.setFixedSize(70, 30)
        self.cancel_button.clicked.connect(self.reject)

        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)

    # ── 显示 Tab ──────────────────────────────────────────────
    def _create_display_tab(self):
        widget = QWidget()
        layout = QFormLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        self.interval_combo = QComboBox()
        self.interval_combo.addItems(["15秒", "30秒", "60秒", "5分钟", "10分钟"])
        self.interval_combo.setCurrentText("60秒")

        font_row = QHBoxLayout()
        self.font_slider = QSlider(Qt.Orientation.Horizontal)
        self.font_slider.setMinimum(10)
        self.font_slider.setMaximum(24)
        self.font_slider.setValue(14)
        self.font_label = QLabel("14 px")
        self.font_label.setFixedWidth(48)
        self.font_slider.valueChanged.connect(
            lambda v: self.font_label.setText(f"{v} px")
        )
        font_row.addWidget(self.font_slider)
        font_row.addWidget(self.font_label)

        # 字体粗细下拉
        self.font_weight_combo = QComboBox()
        for key, label, _weight in FONT_WEIGHT_OPTIONS:
            self.font_weight_combo.addItem(label, key)
        self.font_weight_combo.setCurrentIndex(1)

        self.auto_start_check = QCheckBox("随 Windows 启动（开机自动运行）")
        self.auto_start_check.setToolTip(
            "勾选后程序将在 Windows 开机时自动启动\n仅影响当前用户，无需管理员权限"
        )

        layout.addRow("刷新间隔：", self.interval_combo)
        layout.addRow("字体大小：", font_row)
        layout.addRow("字体粗细：", self.font_weight_combo)
        layout.addRow("开机启动：", self.auto_start_check)

        return widget

    # ── 外观 Tab ──────────────────────────────────────────────
    def _create_appearance_tab(self):
        widget = QWidget()
        layout = QFormLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        opacity_row = QHBoxLayout()
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setMinimum(30)
        self.opacity_slider.setMaximum(100)
        self.opacity_slider.setValue(90)
        self.opacity_label = QLabel("90 %")
        self.opacity_label.setFixedWidth(48)
        self.opacity_slider.valueChanged.connect(
            lambda v: self.opacity_label.setText(f"{v} %")
        )
        opacity_row.addWidget(self.opacity_slider)
        opacity_row.addWidget(self.opacity_label)

        layout.addRow("背景透明度：", opacity_row)

        # 窗口可拖拽缩放 + 内容自适应大小
        self.window_resizable_check = QCheckBox("窗口可拖拽缩放（边缘/角落）")
        self.window_resizable_check.setChecked(True)
        self.content_autofit_check = QCheckBox("窗口内容可自适应大小")
        self.content_autofit_check.setChecked(True)
        layout.addRow("窗口缩放：", self.window_resizable_check)
        layout.addRow("内容自适应：", self.content_autofit_check)

        return widget

    # ── 窗口管理 Tab ──────────────────────────────────────────
    def _create_window_mgmt_tab(self):
        widget = QWidget()
        outer = QVBoxLayout(widget)
        outer.setContentsMargins(12, 12, 12, 12)
        outer.setSpacing(8)

        # 标题行
        header_layout = QHBoxLayout()
        title_label = QLabel("所有汇率窗口")
        title_label.setObjectName("section_title")
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        self.window_count_label = QLabel("")
        self.window_count_label.setObjectName("count_label")
        header_layout.addWidget(self.window_count_label)
        outer.addLayout(header_layout)

        # 说明
        hint = QLabel("关闭的窗口数据会保留，可随时重新开启。勾选「保持打开」重启后自动恢复。")
        hint.setObjectName("hint_label")
        outer.addWidget(hint)

        # 窗口列表（可滚动）
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.window_list_widget = QWidget()
        self.window_list_layout = QVBoxLayout(self.window_list_widget)
        self.window_list_layout.setContentsMargins(0, 0, 0, 0)
        self.window_list_layout.setSpacing(4)
        self.window_list_layout.addStretch()

        scroll.setWidget(self.window_list_widget)
        outer.addWidget(scroll, 1)

        self._reload_window_list()
        return widget

    def _reload_window_list(self):
        """从 config 读取全部窗口记录并刷新 UI"""
        layout = self.window_list_layout
        # 清除旧行（保留末尾 stretch）
        while layout.count() > 1:
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                sub = item.layout()
                while sub.count():
                    c = sub.takeAt(0)
                    if c.widget():
                        c.widget().deleteLater()

        cfg = load_config()
        all_widgets = cfg.get("widgets", [])

        if not all_widgets:
            empty_label = QLabel("（暂无窗口记录）")
            empty_label.setObjectName("hint_label")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.insertWidget(0, empty_label)
            self.window_count_label.setText("")
            return

        open_count = sum(1 for w in all_widgets if not w.get("closed", False))
        closed_count = len(all_widgets) - open_count
        keep_count = sum(1 for w in all_widgets if w.get("keep_open", False))
        self.window_count_label.setText(f"开启 {open_count}  关闭 {closed_count}  保持打开 {keep_count}")

        for w_cfg in all_widgets:
            wid = w_cfg.get("id", 0)
            base = w_cfg.get("base", "?")
            target = w_cfg.get("target", "?")
            is_closed = w_cfg.get("closed", False)
            is_keep_open = w_cfg.get("keep_open", False)

            row_widget = QFrame()
            row_widget.setObjectName("window_row_closed" if is_closed else "window_row")
            row_layout = QHBoxLayout(row_widget)
            row_layout.setContentsMargins(8, 5, 8, 5)
            row_layout.setSpacing(8)

            # ID
            id_label = QLabel(f"#{wid}")
            id_label.setFixedWidth(32)
            id_label.setObjectName("window_id")

            # 国旗
            base_flag = _load_flag_pixmap(base.lower(), 24, 16)
            target_flag = _load_flag_pixmap(target.lower(), 24, 16)

            base_flag_label = QLabel()
            base_flag_label.setFixedSize(26, 18)
            if not base_flag.isNull():
                base_flag_label.setPixmap(base_flag)

            arrow_label = QLabel("→")
            arrow_label.setObjectName("arrow_label")

            target_flag_label = QLabel()
            target_flag_label.setFixedSize(26, 18)
            if not target_flag.isNull():
                target_flag_label.setPixmap(target_flag)

            # 货币对文字
            pair_label = QLabel(f"{base} → {target}")
            pair_label.setObjectName("pair_label")

            # 状态标签
            status_label = QLabel("🔴 已关闭" if is_closed else "🟢 运行中")
            status_label.setFixedWidth(72)
            status_label.setObjectName("status_closed" if is_closed else "status_open")

            # 保持打开复选框
            keep_open_check = QCheckBox("保持打开")
            keep_open_check.setChecked(is_keep_open)
            keep_open_check.setObjectName("keep_open_check")
            keep_open_check.setToolTip("勾选后程序重启时自动恢复此窗口")
            keep_open_check.stateChanged.connect(
                lambda state, _id=wid: self._toggle_keep_open(_id, state == Qt.CheckState.Checked.value)
            )

            # 操作按钮
            if is_closed:
                action_btn = QPushButton("▶ 开启")
                action_btn.setFixedSize(68, 26)
                action_btn.setObjectName("btn_reopen_window")
                action_btn.setToolTip(f"重新打开 {base}→{target} 窗口")
                action_btn.clicked.connect(lambda _, _id=wid: self._reopen_window(_id))
            else:
                action_btn = QPushButton("■ 关闭")
                action_btn.setFixedSize(68, 26)
                action_btn.setObjectName("btn_close_window")
                action_btn.setToolTip(f"关闭 {base}→{target} 窗口（数据保留）")
                action_btn.clicked.connect(lambda _, _id=wid: self._close_window_by_id(_id))

            # 删除按钮
            del_btn = QPushButton("🗑")
            del_btn.setFixedSize(28, 26)
            del_btn.setObjectName("btn_delete_window")
            del_btn.setToolTip(f"删除 {base}→{target} 窗口记录")
            del_btn.clicked.connect(lambda _, _id=wid: self._delete_window(_id))

            row_layout.addWidget(id_label)
            row_layout.addWidget(base_flag_label)
            row_layout.addWidget(arrow_label)
            row_layout.addWidget(target_flag_label)
            row_layout.addWidget(pair_label, 1)
            row_layout.addWidget(status_label)
            row_layout.addWidget(keep_open_check)
            row_layout.addWidget(action_btn)
            row_layout.addWidget(del_btn)

            layout.insertWidget(layout.count() - 1, row_widget)

    def _close_window_by_id(self, widget_id: int):
        """从设置对话框关闭指定 ID 窗口"""
        self.signal_close_window.emit(widget_id)
        # 从内存列表移除
        self._windows = [w for w in self._windows if getattr(w, "widget_id", None) != widget_id]
        self._reload_window_list()

    def _reopen_window(self, widget_id: int):
        """从设置对话框重新开启指定 ID 窗口"""
        self.signal_reopen_window.emit(widget_id)
        self._reload_window_list()

    def _delete_window(self, widget_id: int):
        """彻底删除窗口记录"""
        cfg = load_config()
        widgets = cfg.get("widgets", [])
        # 查找窗口信息用于确认对话框
        target = next((w for w in widgets if w.get("id") == widget_id), None)
        if not target:
            return

        base = target.get("base", "?")
        target_cur = target.get("target", "?")
        is_open = not target.get("closed", False)

        msg = f"确定要删除窗口 {base} → {target_cur} 吗？"
        if is_open:
            msg += "\n该窗口正在运行，将被关闭并删除记录。"
        else:
            msg += "\n窗口记录将被永久删除。"

        reply = show_styled_message(
            self, "删除窗口", msg,
            icon=QMessageBox.Icon.Question,
            buttons=QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            default_button=QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        # 如果窗口正在运行，先关闭它
        if is_open:
            self.signal_close_window.emit(widget_id)
            self._windows = [w for w in self._windows if getattr(w, "widget_id", None) != widget_id]

        # 从 config 中删除记录
        cfg["widgets"] = [w for w in widgets if w.get("id") != widget_id]
        save_config(cfg)

        self._reload_window_list()

    def _toggle_keep_open(self, widget_id: int, checked: bool):
        """切换窗口的保持打开状态"""
        cfg = load_config()
        for w in cfg.get("widgets", []):
            if w.get("id") == widget_id:
                w["keep_open"] = checked
                break
        save_config(cfg)
        self._reload_window_list()

    def _update_window_count(self):
        """更新窗口计数（兼容旧调用）"""
        self._reload_window_list()

    # ── 货币管理 Tab ──────────────────────────────────────────
    def _create_currency_mgmt_tab(self):
        widget = QWidget()
        outer = QVBoxLayout(widget)
        outer.setContentsMargins(12, 12, 12, 12)
        outer.setSpacing(8)

        # ── 添加区 ──
        add_group = QFrame()
        add_group.setObjectName("add_group")
        add_layout = QVBoxLayout(add_group)
        add_layout.setContentsMargins(10, 10, 10, 10)
        add_layout.setSpacing(6)

        hint = QLabel("输入货币代码（如 BTC、MXN）或中文名称，自动匹配货币信息")
        hint.setObjectName("hint_label")
        hint.setWordWrap(True)
        add_layout.addWidget(hint)

        input_row = QHBoxLayout()
        input_row.setSpacing(6)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("货币代码或名称，如 MXN / 墨西哥")
        self.search_input.setFixedHeight(30)
        self.search_input.textChanged.connect(self._on_search_changed)

        self.match_combo = QComboBox()
        self.match_combo.setFixedHeight(30)
        self.match_combo.setMinimumWidth(200)
        self.match_combo.currentIndexChanged.connect(self._on_match_selected)

        self.btn_add = QPushButton("➕ 添加")
        self.btn_add.setFixedSize(72, 30)
        self.btn_add.setObjectName("btn_add")
        self.btn_add.clicked.connect(self._add_currency)

        input_row.addWidget(self.search_input, 2)
        input_row.addWidget(self.match_combo, 3)
        input_row.addWidget(self.btn_add)
        add_layout.addLayout(input_row)

        # 自动填充预览行
        preview_row = QHBoxLayout()
        preview_row.setSpacing(10)
        self.preview_flag = QLabel()
        self.preview_flag.setFixedSize(28, 18)
        self.preview_code = QLabel("—")
        self.preview_code.setObjectName("preview_code")
        self.preview_name = QLabel("")
        self.preview_name.setObjectName("preview_name")
        self.preview_symbol = QLabel("")
        self.preview_symbol.setObjectName("preview_symbol")

        preview_row.addWidget(self.preview_flag)
        preview_row.addWidget(self.preview_code)
        preview_row.addWidget(self.preview_name)
        preview_row.addWidget(self.preview_symbol)
        preview_row.addStretch()
        add_layout.addLayout(preview_row)

        outer.addWidget(add_group)

        # ── 分隔 ──
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setObjectName("sep_line")
        outer.addWidget(sep)

        # ── 已有货币列表（可滚动）──
        list_label = QLabel("已启用货币（勾选/取消启用，点删除移除）")
        list_label.setObjectName("hint_label")
        outer.addWidget(list_label)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.currency_list_widget = QWidget()
        self.currency_list_layout = QVBoxLayout(self.currency_list_widget)
        self.currency_list_layout.setContentsMargins(0, 0, 0, 0)
        self.currency_list_layout.setSpacing(2)
        self.currency_list_layout.addStretch()

        scroll.setWidget(self.currency_list_widget)
        outer.addWidget(scroll, 1)

        self._reload_currency_list()

        # 初始化搜索匹配列表
        self._refresh_match_combo("")

        return widget

    # ── 搜索输入变化 ──────────────────────────────────────────
    def _on_search_changed(self, text: str):
        self._refresh_match_combo(text.strip())

    def _refresh_match_combo(self, query: str):
        self.match_combo.blockSignals(True)
        self.match_combo.clear()

        existing = set(self.currency_manager.get_all_currencies().keys())
        results = []

        q = query.upper()
        for code, info in WORLD_CURRENCIES.items():
            if code in existing:
                continue
            name = info.get("name", "")
            name_en = info.get("name_en", "")
            if (
                not query
                or q in code
                or query.lower() in name
                or query.lower() in name_en.lower()
            ):
                results.append((code, info))

        if not results:
            self.match_combo.addItem("— 未找到匹配货币 —", None)
            self._clear_preview()
        else:
            for code, info in results[:60]:  # 最多显示60条
                name = info.get("name", "")
                name_en = info.get("name_en", "")
                symbol = info.get("symbol", "")
                display = f"{code}  {name} / {name_en}  ({symbol})"
                flag = info.get("flag", code.lower())
                flag_px = _load_flag_pixmap(flag)
                if not flag_px.isNull():
                    self.match_combo.addItem(QIcon(flag_px), display, code)
                else:
                    self.match_combo.addItem(display, code)

        self.match_combo.blockSignals(False)
        # 触发一次预览更新
        self._on_match_selected(self.match_combo.currentIndex())

    def _on_match_selected(self, index: int):
        code = self.match_combo.itemData(index)
        if not code or code not in WORLD_CURRENCIES:
            self._clear_preview()
            return
        info = WORLD_CURRENCIES[code]
        # 更新预览
        flag = info.get("flag", code.lower())
        flag_px = _load_flag_pixmap(flag, 28, 18)
        if not flag_px.isNull():
            self.preview_flag.setPixmap(flag_px)
        else:
            self.preview_flag.clear()

        self.preview_code.setText(f"<b>{code}</b>")
        self.preview_name.setText(f"{info.get('name','')} / {info.get('name_en','')}")
        self.preview_symbol.setText(f"符号：{info.get('symbol','')}")

    def _clear_preview(self):
        self.preview_flag.clear()
        self.preview_code.setText("—")
        self.preview_name.setText("")
        self.preview_symbol.setText("")

    # ── 添加货币 ─────────────────────────────────────────────
    def _add_currency(self):
        code = self.match_combo.currentData()
        if not code or code not in WORLD_CURRENCIES:
            show_styled_message(
                self, "无法添加", "请先在列表中选择一个有效货币。",
                icon=QMessageBox.Icon.Warning,
            )
            return

        info = WORLD_CURRENCIES[code]
        existing = self.currency_manager.get_all_currencies()
        if code in existing:
            show_styled_message(self, "已存在", f"{code} 已在货币列表中。")
            return

        # 写入 currencies.json
        all_currencies = self.currency_manager.currencies
        all_currencies[code] = {
            "name":    info.get("name", code),
            "name_en": info.get("name_en", ""),
            "symbol":  info.get("symbol", ""),
            "flag":    info.get("flag", code.lower()),
            "enabled": True,
        }
        from core.config import save_currencies
        save_currencies(all_currencies)
        self.currency_manager.reload()

        # 清空搜索
        self.search_input.clear()
        self._refresh_match_combo("")
        self._reload_currency_list()

    # ── 删除货币 ─────────────────────────────────────────────
    def _remove_currency(self, code: str):
        self.currency_manager.remove_currency(code)
        self._reload_currency_list()

    # ── 刷新货币列表 UI ──────────────────────────────────────
    def _reload_currency_list(self):
        layout = self.currency_list_layout
        # 清除旧行（保留末尾 stretch）
        while layout.count() > 1:
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                # 清理嵌套 layout
                sub = item.layout()
                while sub.count():
                    c = sub.takeAt(0)
                    if c.widget():
                        c.widget().deleteLater()

        currencies = self.currency_manager.get_all_currencies()
        for code, info in currencies.items():
            row_widget = QFrame()
            row_widget.setObjectName("currency_row")
            row_layout = QHBoxLayout(row_widget)
            row_layout.setContentsMargins(4, 2, 4, 2)
            row_layout.setSpacing(8)

            # 国旗
            flag = info.get("flag", code.lower())
            flag_px = _load_flag_pixmap(flag, 28, 18)
            flag_label = QLabel()
            flag_label.setFixedSize(30, 20)
            if not flag_px.isNull():
                flag_label.setPixmap(flag_px)

            # 启用/禁用 checkbox
            check = QCheckBox(code)
            check.setFixedWidth(56)
            check.setChecked(info.get("enabled", True))
            check.stateChanged.connect(
                lambda state, c=code: self.currency_manager.set_enabled(
                    c, state == Qt.CheckState.Checked.value
                )
            )

            name_label = QLabel(
                f"{info.get('name', '')} / {info.get('name_en', '')}  "
                f"<span style='color:#888'>({info.get('symbol', '')})</span>"
            )
            name_label.setTextFormat(Qt.TextFormat.RichText)

            del_button = QPushButton("🗑")
            del_button.setFixedSize(28, 24)
            del_button.setObjectName("btn_del")
            del_button.setToolTip(f"删除 {code}")
            del_button.clicked.connect(lambda _, c=code: self._remove_currency(c))

            row_layout.addWidget(flag_label)
            row_layout.addWidget(check)
            row_layout.addWidget(name_label, 1)
            row_layout.addWidget(del_button)

            # 插入到 stretch 之前
            layout.insertWidget(layout.count() - 1, row_widget)

    # ── 读写设置 ──────────────────────────────────────────────
    def _load_settings(self):
        config = load_config()
        global_settings = config.get("global", {})

        interval = global_settings.get("refresh_interval_sec", 60)
        if interval < 60:
            interval_text = f"{interval}秒"
        elif interval < 3600:
            mins = interval // 60
            interval_text = f"{interval}秒" if mins == 0 else (
                f"{mins}分钟" if interval % 60 == 0 else f"{interval}秒"
            )
        else:
            interval_text = f"{interval // 60}分钟"

        # 映射到下拉
        mapping = {15: "15秒", 30: "30秒", 60: "60秒", 300: "5分钟", 600: "10分钟"}
        self.interval_combo.setCurrentText(mapping.get(interval, "60秒"))

        self.font_slider.setValue(global_settings.get("font_size", 14))
        # 字体粗细：先标准化，再定位下拉项
        current_weight_key = resolve_font_weight_key(
            global_settings.get("font_weight", "normal")
        )
        weight_idx = self.font_weight_combo.findData(current_weight_key)
        self.font_weight_combo.setCurrentIndex(weight_idx if weight_idx >= 0 else 1)
        self.opacity_slider.setValue(global_settings.get("bg_opacity", 90))
        self.window_resizable_check.setChecked(global_settings.get("window_resizable", True))
        self.content_autofit_check.setChecked(global_settings.get("window_content_autofit", True))
        self.auto_start_check.setChecked(global_settings.get("auto_start", False))

    def _save_settings(self):
        from core.config import set_auto_start

        config = load_config()

        interval_map = {"15秒": 15, "30秒": 30, "60秒": 60, "5分钟": 300, "10分钟": 600}
        interval = interval_map.get(self.interval_combo.currentText(), 60)
        auto_start = self.auto_start_check.isChecked()

        # 合并保存：保留既有 global 键（如 font_weight 之外的其它自定义项），不整体替换
        global_cfg = config.get("global", {})
        global_cfg.update({
            "refresh_interval_sec": interval,
            "font_size": self.font_slider.value(),
            "font_weight": self.font_weight_combo.currentData() or "normal",
            "bg_opacity": self.opacity_slider.value(),
            "bg_color": global_cfg.get("bg_color", "#1E1E1E"),
            "theme": global_cfg.get("theme", "dark"),
            "auto_start": auto_start,
            "window_resizable": self.window_resizable_check.isChecked(),
            "window_content_autofit": self.content_autofit_check.isChecked(),
        })
        config["global"] = global_cfg

        save_config(config)
        set_auto_start(auto_start)
        self.accept()
