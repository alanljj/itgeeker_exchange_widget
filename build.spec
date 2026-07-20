# -*- mode: python ; coding: utf-8 -*-
import os
import glob
from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files

block_cipher = None

project_root = Path(SPECPATH)

a = Analysis(
    [os.path.join(project_root, "main.py")],
    pathex=[str(project_root)],
    binaries=[],
    datas=[
        (str(project_root / "flags"), "flags"),
        (str(project_root / "data" / "currencies.json"), "data"),
        (str(project_root / "resources"), "resources"),
    ],
    hiddenimports=[
        "PySide6.QtCore",
        "PySide6.QtGui",
        "PySide6.QtWidgets",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ITGeekerExchangeWidget',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(project_root / "resources" / "icon.ico"),
    version=str(project_root / "version_info.txt"),
)
