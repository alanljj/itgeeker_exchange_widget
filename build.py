#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""一键打包入口（项目根目录）。

用法:
    python build.py            # uv 环境下 `uv run python build.py`
    python build.py [PyInstaller参数...]  # 追加参数透传给 PyInstaller

执行 `python -m PyInstaller build.spec --clean --noconfirm`。
归档逻辑在 `build.spec` 内：每次打包前保留前一版本 exe，
重命名为 `ITGeekerExchangeWidget_v<版本号>[.exe]`，不删除（见 `core/build_archive.py`）。
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SPEC = ROOT / "build.spec"


def main(argv=None) -> int:
    extra = list(sys.argv[1:] if argv is None else argv)
    cmd = [sys.executable, "-m", "PyInstaller", str(SPEC), "--clean", "--noconfirm", *extra]
    print("[build] " + " ".join(cmd))
    return subprocess.call(cmd, cwd=str(ROOT))


if __name__ == "__main__":
    raise SystemExit(main())
