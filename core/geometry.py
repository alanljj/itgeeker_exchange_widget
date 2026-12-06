# -*- coding: utf-8 -*-
"""多显示器窗口几何：硬件唯一标识 + 工作区归一化比例 + 原生定位。

目标：显示器休眠唤醒 / 重启后，窗口不“漂移”到相邻屏幕。

- 保存：窗口左上角相对当前所在显示器 **工作区（work area / availableGeometry）**
  的归一化比例 relX / relY（不存绝对像素）+ 真实宽高 + 屏幕硬件唯一标识。
- 恢复：先按唯一标识找到目标显示器 **当前** 工作区，再乘以 relX/relY 还原
  绝对坐标，并用 **原生 API** 定位，绕过框架/系统的边界自动吸附与钳制。
- 休眠唤醒/布局变化后 **防抖延迟** 重新定位（见 `DisplayChangeFilter` +
  `QScreen` 信号，调用方对 QTimer 做 singleShot 防抖）。

Windows 走 `ctypes` + Win32 `SetWindowPos` / `EnumDisplayDevicesW`；
其它平台退化为 Qt `QScreen` + `QWidget.move/resize`。
"""
import os

# ── Win32 常量 ────────────────────────────────────────────────
SWP_NOSIZE = 0x0001
SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010
SWP_NOSENDCHANGING = 0x0400  # 绕过系统边界自动吸附/钳制

WM_SETTINGCHANGE = 0x001A
WM_DISPLAYCHANGE = 0x007E
WM_DEVICECHANGE = 0x0219
WM_POWERBROADCAST = 0x0218
WM_WTSSESSION_CHANGE = 0x02B1
WM_DPICHANGED = 0x02E0
WM_DWMCOMPOSITIONCHANGED = 0x031E

PBT_APMRESUMESUSPEND = 0x0007
PBT_APMRESUMEAUTOMATIC = 0x0012
WTS_SESSION_UNLOCK = 0x0008
WTS_SESSION_DESKTOP_READY = 0x000F

# 触发“重新定位”的系统消息
REPOSITION_MSGS = {
    WM_SETTINGCHANGE,
    WM_DISPLAYCHANGE,
    WM_DEVICECHANGE,
    WM_WTSSESSION_CHANGE,
    WM_DPICHANGED,
    WM_DWMCOMPOSITIONCHANGED,
}
# 仅这些 PBT_* 属于“唤醒恢复”
RESUME_WPARAMS = {PBT_APMRESUMESUSPEND, PBT_APMRESUMEAUTOMATIC}
# 仅这些 WTS_* 属于“会话可用/解锁”
WTS_WPARAMS = {WTS_SESSION_UNLOCK, WTS_SESSION_DESKTOP_READY}


def _win32():
    try:
        import ctypes

        return ctypes.windll.user32
    except Exception:
        return None


def win32_device_id(device_name: str) -> str:
    """Windows 硬件唯一标识：DISPLAY_DEVICEW.DeviceID / DeviceString。"""
    if not device_name:
        return ""
    user32 = _win32()
    if user32 is None:
        return ""
    try:
        import ctypes

        class DISPLAY_DEVICEW(ctypes.Structure):
            _fields_ = [
                ("cb", ctypes.c_ulong),
                ("DeviceName", ctypes.c_wchar * 32),
                ("DeviceString", ctypes.c_wchar * 128),
                ("StateFlags", ctypes.c_ulong),
                ("DeviceID", ctypes.c_wchar * 128),
                ("DeviceKey", ctypes.c_wchar * 128),
            ]

        EDD_GET_DEVICE_INTERFACE_NAME = 1
        dd = DISPLAY_DEVICEW()
        dd.cb = ctypes.sizeof(dd)
        # iDevNum=0: 显卡；iDevNum=1: 该显示器自身的硬件 id
        if user32.EnumDisplayDevicesW(device_name, 1, ctypes.byref(dd), EDD_GET_DEVICE_INTERFACE_NAME):
            return dd.DeviceID or dd.DeviceString or device_name
        if user32.EnumDisplayDevicesW(device_name, 0, ctypes.byref(dd), 0):
            return dd.DeviceID or dd.DeviceString or device_name
    except Exception:
        return ""
    return ""


def screen_key(screen) -> str:
    """屏幕稳定标识：硬件 id + name + serial + manufacturer + model。"""
    if screen is None:
        return ""
    name = _safe(screen.name)
    hw = win32_device_id(name) if os.name == "nt" else ""
    parts = [
        hw,
        name,
        _safe(screen.serialNumber),
        _safe(screen.manufacturer),
        _safe(screen.model),
    ]
    key = "|".join(p for p in parts if p)
    return key or name


def _safe(fn) -> str:
    try:
        v = fn()
        return "" if v is None else str(v)
    except Exception:
        return ""


def find_screen(app, saved: dict):
    """按保存的硬件唯一标识找到目标显示器；找不到回退 primary。"""
    screens = []
    try:
        screens = list(app.screens())
    except Exception:
        screens = []
    if not screens:
        return app.primaryScreen() if app is not None else None

    key = saved.get("screen") or ""
    name = saved.get("screen_name") or ""
    serial = saved.get("screen_serial") or ""

    # 1) 精确匹配组合 key
    if key:
        for s in screens:
            if screen_key(s) == key:
                return s
    # 2) 按硬件 id / name / serial 子串匹配
    for s in screens:
        sk = screen_key(s)
        if key and (key in sk or sk in key):
            return s
        if name and _safe(s.name) == name:
            return s
        if serial and _safe(s.serialNumber) == serial:
            return s
    # 3) 回退主屏
    try:
        return app.primaryScreen()
    except Exception:
        return screens[0]


def native_move_to(window, x: float, y: float, w: int | None = None, h: int | None = None) -> None:
    """定位窗口；Windows 用 Win32 SetWindowPos 绕过边界自动吸附/钳制。"""
    xi = int(round(x)); yi = int(round(y))
    if os.name == "nt":
        user32 = _win32()
        if user32 is not None:
            try:
                hwnd = int(window.winId())
                flags = SWP_NOZORDER | SWP_NOACTIVATE | SWP_NOSENDCHANGING
                if w is None or h is None:
                    flags |= SWP_NOSIZE
                    cx = 0; cy = 0
                else:
                    cx = int(w); cy = int(h)
                user32.SetWindowPos(hwnd, 0, xi, yi, cx, cy, flags)
                return
            except Exception:
                pass
    # 非 Windows / 失败兜底：Qt
    try:
        window.move(xi, yi)
        if w is not None and h is not None:
            window.resize(int(w), int(h))
    except Exception:
        try:
            window.setGeometry(xi, yi, int(w or window.width()), int(h or window.height()))
        except Exception:
            pass


class DisplayChangeFilter:
    """拦截 Windows 显示/休眠/DPI/会话消息，转交 owner 防抖重新定位。

    作为 `QAbstractNativeEventFilter` 子类使用（见 `install`）。
    """

    def __init__(self, owner):
        self.owner = owner
        self._filter = None

    def install(self, app):
        try:
            from PySide6.QtCore import QAbstractNativeEventFilter

            owner = self.owner

            class _Filter(QAbstractNativeEventFilter):
                def nativeEventFilter(self, eventType, message):  # noqa: N802
                    try:
                        if os.name == "nt" and eventType in (b"windows_generic_MSG", b"windows_dispatcher_MSG"):
                            msg = _read_msg(message)
                            if msg is not None:
                                mid = msg[0]; wparam = msg[1]
                                if _should_reposition(mid, wparam):
                                    owner._schedule_restore(_delay_for(mid))
                    except Exception:
                        pass
                    return False

            self._filter = _Filter()
            app.installNativeEventFilter(self._filter)
        except Exception:
            self._filter = None
        return self


def _should_reposition(mid: int, wparam: int) -> bool:
    if mid in (WM_DISPLAYCHANGE, WM_DPICHANGED, WM_DEVICECHANGE, WM_DWMCOMPOSITIONCHANGED,
               WM_SETTINGCHANGE, WM_DISPLAYCHANGE):
        return True
    if mid == WM_POWERBROADCAST:
        return wparam in RESUME_WPARAMS
    if mid == WM_WTSSESSION_CHANGE:
        return wparam in WTS_WPARAMS
    return False


def _delay_for(mid: int) -> int:
    # 等操作系统彻底完成多屏布局：休眠唤醒/显示器变化给更长防抖
    if mid in (WM_POWERBROADCAST, WM_WTSSESSION_CHANGE, WM_DISPLAYCHANGE, WM_DEVICECHANGE):
        return 1500
    return 800


def _read_msg(message):
    """从 PySide6 nativeEventFilter 的 message 解析 (message_id, wParam)。"""
    import ctypes

    class MSG(ctypes.Structure):
        _fields_ = [
            ("hwnd", ctypes.c_void_p),
            ("message", ctypes.c_uint),
            ("wParam", ctypes.c_size_t),
            ("lParam", ctypes.c_ssize_t),
            ("time", ctypes.c_uint32),
            ("pt_x", ctypes.c_long),
            ("pt_y", ctypes.c_long),
        ]

    try:
        addr = int(message)
    except Exception:
        addr = ctypes.cast(message, ctypes.c_void_p).value
    if not addr:
        return None
    msg = ctypes.cast(addr, ctypes.POINTER(MSG)).contents
    return (int(msg.message), int(msg.wParam))
