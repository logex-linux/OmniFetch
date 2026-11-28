# -*- mode: python ; coding: utf-8 -*-
# Builds BOTH:
#   1. dist/OmniFetch.exe             (single-file standalone .exe, stripped of unused OpenGL/QML DLLs)
#   2. dist/OmniFetch/OmniFetch.exe   (portable folder build, zero %TEMP% extraction)

from pathlib import Path

ROOT = Path(SPECPATH)

EXCLUDED_MODULES = [
    "PySide6.QtWebEngine",
    "PySide6.QtWebEngineCore",
    "PySide6.QtWebEngineWidgets",
    "PySide6.QtQml",
    "PySide6.QtQuick",
    "PySide6.QtQuickWidgets",
    "PySide6.Qt3DCore",
    "PySide6.Qt3DRender",
    "PySide6.QtMultimedia",
    "PySide6.QtMultimediaWidgets",
    "PySide6.QtCharts",
    "PySide6.QtSql",
    "PySide6.QtPdf",
    "PySide6.QtPdfWidgets",
    "PySide6.QtDesigner",
    "PySide6.QtPositioning",
    "PySide6.QtSensors",
    "PySide6.QtSerialPort",
    "PySide6.QtBluetooth",
    "PySide6.QtNfc",
    "PySide6.QtVirtualKeyboard",
    "PySide6.QtTest",
    "PySide6.QtSvg",
    "PySide6.QtSvgWidgets",
    "PySide6.QtOpenGL",
    "PySide6.QtOpenGLWidgets",
    "PySide6.QtPrintSupport",
    "PySide6.QtNetwork",
    "tkinter",
    "unittest",
]

# Unused heavy Qt/Mesa binaries that PyInstaller's QtGui hook pulls in automatically
# even when QtOpenGL/QtQml are excluded. OmniFetch uses pure 2D QPainter (no OpenGL).
DROP_BINARY_FRAGMENTS = (
    "opengl32sw.dll",
    "d3dcompiler_47.dll",
    "qt6opengl",
    "qt6qml",
    "qt6quick",
    "qt6pdf",
    "qt6svg",
    "qt6network",
    "qt6virtualkeyboard",
    "qt6shadertools",
    "qt6dbus",
    "qtvirtualkeyboard",
    "qsvgicon",
    "qsvg.dll",
    "qpdf.dll",
    "qgenericbearer",
    "qnetworklistmanager",
    "qdirect2d",
    "qminimal",
    "qoffscreen",
)

DROP_DATA_FRAGMENTS = (
    "translations",
    "qml",
)


def _keep_binary(entry) -> bool:
    name = (entry[0] + " " + entry[1]).lower().replace("\\", "/")
    return not any(frag in name for frag in DROP_BINARY_FRAGMENTS)


def _keep_data(entry) -> bool:
    name = (entry[0] + " " + entry[1]).lower().replace("\\", "/")
    return not any(frag in name for frag in DROP_DATA_FRAGMENTS)


a = Analysis(
    [str(ROOT / "main.py")],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[(str(ROOT / "assets" / "OmniFetch.ico"), "assets")],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=EXCLUDED_MODULES,
    noarchive=False,
)

a.binaries = [b for b in a.binaries if _keep_binary(b)]
a.datas = [d for d in a.datas if _keep_data(d)]

pyz = PYZ(a.pure)

# 1. Single-file standalone .exe
exe_onefile = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="OmniFetch",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(ROOT / "assets" / "OmniFetch.ico"),
)

# 2. Portable directory build (zero %TEMP% decompression — immune to strict AV temp locks)
exe_dir = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="OmniFetch",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(ROOT / "assets" / "OmniFetch.ico"),
)

coll = COLLECT(
    exe_dir,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="OmniFetch-portable",
)
