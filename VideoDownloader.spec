# -*- mode: python ; coding: utf-8 -*-

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

hiddenimports = collect_submodules("yt_dlp")
datas = [("resources/app_icon.png", "resources")]

try:
    hiddenimports += collect_submodules("yt_dlp_ejs")
    datas += collect_data_files("yt_dlp_ejs")
except Exception:
    pass

a = Analysis(
    ["main.py"],
    pathex=[SPECPATH],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
# The Codex desktop build environment adds document-tool runtimes to PATH.
# Do not let PyInstaller bundle unrelated Poppler/libheif ICU and API-set DLLs;
# Qt must use the Windows system ICU it uses in the normal Python process.
a.binaries[:] = [
    entry
    for entry in a.binaries
    if "codex-runtimes" not in str(entry[1]).lower()
]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="VideoDownloader",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    icon="resources/app_icon.ico",
    disable_windowed_traceback=False,
)
