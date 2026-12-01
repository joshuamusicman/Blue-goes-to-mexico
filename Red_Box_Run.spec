# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['red_box_mexico.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('ICON.ico', '.'),
        ('ICON.png', '.'),
        ('Red_Vs_Blue.ogg', '.'),
        ('Defense_Remix.ogg', '.'),
        ('Let_It_Go_Remix.ogg', '.'),
    ],
    hiddenimports=['pygame', 'numpy'],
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
    name='Red_Box_Run',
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
    icon='ICON.ico',
)
