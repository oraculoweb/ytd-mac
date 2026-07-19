# -*- mode: python ; coding: utf-8 -*-

import os
from PyInstaller.utils.hooks import collect_all

yt_datas, yt_binaries, yt_hiddenimports = collect_all("yt_dlp")
cert_datas, cert_binaries, cert_hiddenimports = collect_all("certifi")
version = os.environ.get("YTD_MAC_VERSION", "1.0.0")

a = Analysis(
    ["app.py"],
    pathex=[],
    binaries=[
        *yt_binaries,
        *cert_binaries,
        ("vendor/ffmpeg/ffmpeg", "."),
        ("vendor/deno/deno", "."),
    ],
    datas=[*yt_datas, *cert_datas],
    hiddenimports=[*yt_hiddenimports, *cert_hiddenimports],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="ytd-mac",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    target_arch="arm64",
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="ytd-mac",
)
app = BUNDLE(
    coll,
    name="ytd-mac.app",
    icon="assets/AppIcon.icns",
    bundle_identifier="com.oraculoweb.ytd-mac",
    version=version,
    info_plist={
        "CFBundleDisplayName": "ytd-mac",
        "CFBundleShortVersionString": version,
        "CFBundleVersion": version,
        "LSMinimumSystemVersion": "12.0",
        "NSHighResolutionCapable": True,
    },
)
