# -*- coding: utf-8 -*-
"""打包归档：每次 PyInstaller 打包前保留前一版本 exe，并重命名为 原文件名_v<版本>.exe。

`build.spec` 在产出新 exe 之前调用 `archive_previous_exe(...)`。
版本号优先读**已存在 exe 内嵌的 Windows 版本信息**，回退读 `version_info.txt`
的 `ProductVersion` / `core.config.VERSION`，再回退 `unknown`。不删除旧版本。
"""
from __future__ import annotations

import os
import re
import shutil
from datetime import datetime
from pathlib import Path


def read_repo_version(project_root: str | os.PathLike | None) -> str | None:
    """从 version_info.txt(ProductVersion) 或 core/config.py(VERSION) 读版本。"""
    root = Path(project_root) if project_root else Path.cwd()
    # version_info.txt
    try:
        vi = root / "version_info.txt"
        if vi.exists():
            text = vi.read_text(encoding="utf-8", errors="ignore")
            m = re.search(r"u?'ProductVersion'\s*,\s*u?'([0-9][0-9A-Za-z.\-]*)'", text)
            if m:
                return m.group(1)
            m = re.search(r"ProductVersion.*?([0-9]+\.[0-9]+\.[0-9]+(?:\.[0-9]+)?)", text)
            if m:
                return m.group(1)
    except Exception:
        pass
    # core/config.py
    try:
        cfg = root / "core" / "config.py"
        if cfg.exists():
            m = re.search(r'VERSION\s*=\s*["\']([^"\']+)["\']', cfg.read_text(encoding="utf-8", errors="ignore"))
            if m:
                return m.group(1)
    except Exception:
        pass
    return None


def read_exe_version(exe_path: str | os.PathLike) -> str | None:
    """Windows 读取 exe 内嵌的 FileVersion/ProductVersion（PE 版本资源）。非 Windows 返回 None。"""
    if os.name != "nt":
        return None
    try:
        import ctypes

        path = str(exe_path)
        version_dll = ctypes.windll.version
        size = version_dll.GetFileVersionInfoSizeW(path, None)
        if not size:
            return None
        buf = ctypes.create_string_buffer(size)
        if not version_dll.GetFileVersionInfoW(path, 0, size, buf):
            return None
        for value_name in (r"\StringFileInfo\040904B0\ProductVersion", r"\StringFileInfo\040904B0\FileVersion"):
            ptr = ctypes.c_wchar_p()
            length = ctypes.c_uint()
            if version_dll.VerQueryValueW(buf, value_name, ctypes.byref(ptr), ctypes.byref(length)):
                val = ptr.value
                if val:
                    return val
        # 回退：固定文件信息
        ptr = ctypes.c_void_p()
        length = ctypes.c_uint()
        if version_dll.VerQueryValueW(buf, "\\", ctypes.byref(ptr), ctypes.byref(length)):
            # FixedFileInfo.dwFileVersionMS/LS -> x.y.z.w
            data = ctypes.cast(ptr, ctypes.POINTER(ctypes.c_uint32))
            vms = data[2]; vls = data[3]
            ver = f"{vms >> 16}.{vms & 0xFFFF}.{vls >> 16}.{vls & 0xFFFF}"
            if ver != "0.0.0.0":
                return ver
    except Exception:
        return None
    return None


def archive_previous_exe(
    dist_dir: str | os.PathLike,
    exe_name: str,
    project_root: str | os.PathLike | None = None,
) -> Path | None:
    """若 dist_dir/exe_name 已存在，重命名为 原文件名_v<版本>.exe 并保留。

    返回归档后的路径；无旧文件返回 None。目标已存在时追加时间戳避免覆盖。
    """
    dist = Path(dist_dir)
    existing = dist / exe_name
    if not existing.exists():
        return None

    version = (
        read_exe_version(existing)
        or read_repo_version(project_root)
        or "unknown"
    )
    version = str(version).strip() or "unknown"
    # 规范化版本号里不适合文件名的字符
    version = re.sub(r'[\\/:*?"<>|]+', "_", version)

    stem = existing.stem          # ITGeekerExchangeWidget
    suffix = existing.suffix      # .exe / "" （Windows=.exe）
    target = dist / f"{stem}_v{version}{suffix}"

    if target.resolve() == existing.resolve():
        return existing
    if target.exists():
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        target = dist / f"{stem}_v{version}_{ts}{suffix}"

    shutil.move(str(existing), str(target))  # 保留前一版本，不删除
    return target
