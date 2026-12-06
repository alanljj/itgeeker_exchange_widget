import sys
import os
import concurrent.futures
from pathlib import Path

# 抑制 Qt 字体验证警告（找不到某些 OpenType 字形时的无害警告）
# 抑制 Windows 几何尺寸警告（Qt 尝试设置比 Windows 最小窗口限制还小的尺寸）
os.environ.setdefault("QT_LOGGING_RULES", "qt.text.font.db=false;qt.qpa.windows=false")

from PySide6.QtWidgets import QApplication, QDialog
from PySide6.QtCore import Qt, QTimer, QSharedMemory, QSystemSemaphore
from PySide6.QtGui import QIcon

from core import config
from ui.widget_window import WidgetWindow
from ui.settings_dialog import SettingsDialog
from ui.common.tray_menu import TrayMenu
from ui.common.style import (
    get_stylesheet,
    apply_app_font,
    show_styled_message,
    show_about_dialog,
)

# 单实例互斥锁名称
SINGLE_INSTANCE_KEY = "ITGeekerExchangeWidget_SingleInstance"


class SingleInstanceChecker:
    """确保只有一个程序实例运行"""

    def __init__(self):
        self.shared_memory = QSharedMemory(SINGLE_INSTANCE_KEY)
        self.system_semaphore = QSystemSemaphore(SINGLE_INSTANCE_KEY + "_sem", 1)

    def is_running(self) -> bool:
        """检查是否已有实例在运行"""
        # 先尝试创建共享内存
        if self.shared_memory.attach():
            # 共享内存已存在，说明有另一个实例在运行
            self.shared_memory.detach()
            return True

        # 尝试创建共享内存
        if not self.shared_memory.create(1):
            # 创建失败，可能已有实例
            if self.shared_memory.error() == QSharedMemory.SharedMemoryError.AlreadyExists:
                return True
        return False

    def release(self):
        """释放资源"""
        if self.shared_memory.isAttached():
            self.shared_memory.detach()


class App:
    def __init__(self):
        config.ensure_data_dir()
        self._apply_auto_start()

        self.app = QApplication(sys.argv)
        self.app.setApplicationName(config.APP_NAME)
        self.app.setApplicationVersion(config.VERSION)

        # 设置应用图标（任务栏图标）
        if getattr(sys, 'frozen', False):
            icon_path = os.path.join(sys._MEIPASS, "resources", "icon.png")
        else:
            icon_path = os.path.join(os.path.dirname(__file__), "resources", "icon.png")
        app_icon = QIcon(icon_path)
        if not app_icon.isNull():
            self.app.setWindowIcon(app_icon)

        # 同步全局字号/字重到 QApplication，并生成匹配的样式表
        global_cfg = config.load_config().get("global", {})
        apply_app_font(global_cfg)
        self.app.setStyleSheet(get_stylesheet("dark", global_cfg))

        self.executor = concurrent.futures.ThreadPoolExecutor(max_workers=2)

        self.windows = []
        self._create_widgets()
        self._create_tray()

    def _apply_auto_start(self):
        cfg = config.load_config()
        auto_start = cfg.get("global", {}).get("auto_start", False)
        config.set_auto_start(auto_start)

    def _create_widgets(self):
        cfg = config.load_config()
        widgets = cfg.get("widgets", [])
        global_cfg = cfg.get("global", {})

        if not widgets:
            widgets = [
                {
                    "id": 1,
                    "base": "USD",
                    "target": "CNY",
                    "geometry": {"x": 100, "y": 100, "w": 260, "h": 150},
                }
            ]

        for w in widgets:
            is_closed = w.get("closed", False)
            keep_open = w.get("keep_open", False)

            # 跳过已关闭且未设置保持打开的窗口
            if is_closed and not keep_open:
                continue

            # 如果已关闭但设置了保持打开，自动恢复：先清除 closed 标记
            if is_closed and keep_open:
                w["closed"] = False
                config.save_config(cfg)

            window = WidgetWindow(
                widget_id=w.get("id"),
                base=w.get("base", "USD"),
                target=w.get("target", "CNY"),
            )
            window.signal_close.connect(lambda: self._close_window(window))
            window.signal_open_settings.connect(self._open_settings)
            # 启动时应用 config 中保存的字体大小和透明度
            window.set_font_size(global_cfg.get("font_size", 14))
            window.set_background_opacity(global_cfg.get("bg_opacity", 90) / 100)
            window.set_window_resizable(global_cfg.get("window_resizable", True))
            window.set_content_autofit(global_cfg.get("window_content_autofit", True))
            window.show()
            self.windows.append(window)

    def _create_tray(self):
        self.tray = TrayMenu()
        self.tray.set_windows(self.windows)
        self.tray.signal_add_window.connect(self._add_window)
        self.tray.signal_settings.connect(self._open_settings)
        self.tray.signal_about.connect(self._show_about)
        self.tray.signal_quit.connect(self.quit)
        self.tray.show()

    def _add_window(self):
        from ui.common.add_window_dialog import AddWindowDialog

        dialog = AddWindowDialog(self.windows[0] if self.windows else None)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        base, target = dialog.get_currencies()

        # ── 查重：如果配置中已存在相同货币对，直接打开而非新建 ──
        cfg = config.load_config()
        widgets = cfg.get("widgets", [])

        for w in widgets:
            if w.get("base") == base and w.get("target") == target:
                wid = w.get("id")
                is_closed = w.get("closed", False)

                if is_closed:
                    # 已关闭 → 重新打开
                    self._reopen_window(wid)
                    # 提示用户
                    show_styled_message(
                        None, "窗口已存在",
                        f"货币对 {base} → {target} 已存在（已关闭），已为您重新打开。"
                    )
                else:
                    # 已在运行 → 提示
                    show_styled_message(
                        None, "窗口已存在",
                        f"货币对 {base} → {target} 的窗口已在运行中。"
                    )
                return

        # ── 不存在重复，新建窗口 ──
        widget_ids = [w.get("id") for w in widgets]
        new_id = max(widget_ids) + 1 if widget_ids else 1

        window = WidgetWindow(
            widget_id=new_id, base=base, target=target
        )
        window.signal_close.connect(lambda: self._close_window(window))
        window.signal_open_settings.connect(self._open_settings)
        window.show()
        self.windows.append(window)

        # 立即把新窗口写入 config
        cfg = config.load_config()
        widgets = cfg.get("widgets", [])
        widgets.append({
            "id": new_id,
            "base": base,
            "target": target,
            "geometry": {"x": window.x(), "y": window.y(), "w": 260, "h": 150},
            "on_top": True,
            "closed": False,
            "keep_open": False,
        })
        cfg["widgets"] = widgets
        config.save_config(cfg)

    def _close_window(self, window):
        """关闭窗口：隐藏并在 config 中标记 closed=true，记录数据保留"""
        widget_id = getattr(window, "widget_id", None)
        window.close()
        if window in self.windows:
            self.windows.remove(window)

        # 在 config 中标记为 closed，不删除记录
        if widget_id is not None:
            cfg = config.load_config()
            for w in cfg.get("widgets", []):
                if w.get("id") == widget_id:
                    w["closed"] = True
                    break
            config.save_config(cfg)

        if not self.windows:
            self.tray.hide()

    def _reopen_window(self, widget_id: int):
        """重新打开一个已关闭的窗口"""
        cfg = config.load_config()
        for w in cfg.get("widgets", []):
            if w.get("id") == widget_id:
                # 先把 config 里的 closed 改为 false
                w["closed"] = False
                config.save_config(cfg)

                # 创建并显示窗口
                window = WidgetWindow(
                    widget_id=widget_id,
                    base=w.get("base", "USD"),
                    target=w.get("target", "CNY"),
                )
                window.signal_close.connect(lambda: self._close_window(window))
                window.signal_open_settings.connect(self._open_settings)
                # 应用 config 中保存的字体大小和透明度
                global_cfg = cfg.get("global", {})
                window.set_font_size(global_cfg.get("font_size", 14))
                window.set_background_opacity(global_cfg.get("bg_opacity", 90) / 100)
                window.set_window_resizable(global_cfg.get("window_resizable", True))
                window.set_content_autofit(global_cfg.get("window_content_autofit", True))
                window.show()
                self.windows.append(window)

                # 如果托盘之前被隐藏了，重新显示
                if not self.tray.isVisible():
                    self.tray.show()
                self.tray.set_windows(self.windows)
                break

    def _open_settings(self):
        dialog = SettingsDialog(windows=self.windows)
        dialog.signal_close_window.connect(self._close_window_by_id)
        dialog.signal_reopen_window.connect(self._reopen_window)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            # 设置变更后重新应用全局字体与样式表
            cfg = config.load_config()
            global_cfg = cfg.get("global", {})
            apply_app_font(global_cfg)
            self.app.setStyleSheet(get_stylesheet("dark", global_cfg))
            for window in self.windows:
                window.set_font_size(global_cfg.get("font_size", 14))
                window.set_background_opacity(global_cfg.get("bg_opacity", 90) / 100)
                window.set_window_resizable(global_cfg.get("window_resizable", True))
                window.set_content_autofit(global_cfg.get("window_content_autofit", True))
        # 设置对话框关闭后刷新托盘
        self.tray.set_windows(self.windows)

    def _close_window_by_id(self, widget_id: int):
        """根据窗口ID关闭窗口（设置对话框触发）"""
        for window in self.windows:
            if getattr(window, "widget_id", None) == widget_id:
                self._close_window(window)
                self.tray.set_windows(self.windows)
                break

    def _show_about(self):
        show_about_dialog(
            None,
            "关于 ITGeeker Exchange Widget",
            f"ITGeeker Exchange Widget v{config.VERSION}\n\n"
            f"开发者: {config.AUTHOR}\n"
            f"网址: {config.AUTHOR_URL}",
        )

    def run(self):
        self.app.exec()

    def quit(self):
        for window in self.windows:
            window.close()
        self.executor.shutdown(wait=False)
        self.app.quit()


def main():
    app = App()
    app.run()


if __name__ == "__main__":
    main()
