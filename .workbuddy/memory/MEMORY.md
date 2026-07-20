# ITGeeker Exchange Widget 项目记忆

## 技术栈
- PySide6 (Qt for Python) 桌面应用
- PyInstaller 单文件打包 (build.spec)
- 数据存储: JSON (core/config.py)

## 关键路径
- 入口: `main.py` → `App` 类
- 窗口: `ui/widget_window.py` → `WidgetWindow` (无边框置顶窗口)
- 托盘: `ui/common/tray_menu.py` → `TrayMenu`
- 设置: `ui/settings_dialog.py` → `SettingsDialog`
- 配置: `core/config.py` → `load_config()` / `save_config()`
- 数据目录: `data/` (运行时在 %APPDATA%/ITGeekerExchangeWidget/)
- 资源: `resources/icon.png` + `resources/icon.ico`, `flags/*.png`

## 打包注意
- ⚠️ **代码修改完成后不要自动打包！只提示完整打包命令，等用户测试确认后再打包**
- build.spec datas 必须包含 `flags`, `data/currencies.json`, `resources`
- 资源路径必须用 `_resource_path()` 兼容 `sys._MEIPASS` (PyInstaller)
- 打包命令: `cd d:\git_geeker\geeker_dev\python_dev\py_fin\itgeeker_exchange_widget && python -m PyInstaller build.spec --noconfirm`
- exe 被占用时: 可能是 Windows Defender 扫描，等几秒重试
- icon.ico 用于 exe 图标，icon.png 用于运行时窗口/托盘/任务栏图标

## 版本号更新三处
1. `core/config.py` → `VERSION`
2. `version_info.txt` → `filevers`, `prodvers`, `FileVersion`, `ProductVersion`

## 窗口状态管理 (v1.3.2+)
- `closed: true/false` 标记窗口关闭状态，不删除记录
- 启动时只打开 `closed: false` 的窗口
- 设置界面可重新开启已关闭窗口
- `signal_reopen_window` 信号从 SettingsDialog 到 App._reopen_window()

## 右键菜单置顶切换 (v1.3.3+)
- 不用 `setCheckable`，改用文字切换: "📌 取消置顶" / "📌 置顶窗口"
- `_update_on_top_menu_text()` 方法统一管理菜单文字
- `_load_geometry()` 需根据 on_top 状态修正窗口标志
