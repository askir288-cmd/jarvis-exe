# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

genai_datas, genai_binaries, genai_hiddenimports = collect_all("google.genai")

hiddenimports = [
    "core.ai_engine",
    "core.memory",
    "core.protocols",
    "core.monitor",
] + genai_hiddenimports

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=genai_binaries,
    datas=genai_datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="jarvis",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
)
