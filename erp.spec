# -*- mode: python ; coding: utf-8 -*-

import sys
import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        # Incluir la carpeta assets (si existe)
        ('assets', 'assets'),
        # Incluir la base de datos (si existe, para que no se cree vacía)
        # ('datos.db', '.'),
    ],
    hiddenimports=[
        'customtkinter',
        'PIL',
        'PIL._imaging',
        'bcrypt',
        'sqlite3',
        'tkinter',
        'win32print',
        'win32ui',
        'barcode',
        'barcode.writer',
        'barcode.charsets',
        'barcode.base',
        'matplotlib',
        'matplotlib.backends.backend_tkagg',
        'tkcalendar',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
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
    name='ERP_Generations',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # False para que no aparezca consola al ejecutar
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/LOGO.ico',
)