# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

datas = [('D:\\Developement\\digtal_human\\data.db', '.'), ('docs', 'docs'), ('templates', 'templates'), ('static', 'static'), ('D:\\Developement\\digtal_human\\.venv\\Lib\\site-packages\\flasgger\\ui3\\templates', 'ui3/templates'), ('D:\\Developement\\digtal_human\\.venv\\Lib\\site-packages\\flasgger\\ui3\\static', 'ui3/static')]
binaries = []
hiddenimports = ['flasgger', 'flasgger.ui3', 'flasgger.ui3.templates', 'mimetypes', 'yaml', 'openpyxl', 'flask_sqlalchemy', 'sqlalchemy.sql.default_comparator']
tmp_ret = collect_all('flasgger')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]


a = Analysis(
    ['D:\\Developement\\digtal_human\\run.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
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
    a.binaries,
    a.datas,
    [],
    name='digtal_human',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
