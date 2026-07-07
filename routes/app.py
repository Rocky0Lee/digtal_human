import sys
import os
from pathlib import Path
from flask import Flask

# PyInstaller 打包后，需要手动设置模板路径以便 Flasgger 能找到
_template_dir = None
_static_dir = None
if getattr(sys, 'frozen', False):
    _meipass = Path(sys._MEIPASS)
    # flasgger 模板在 _MEIPASS/ui3/templates/flasgger/ 下
    _flasgger_tpl = _meipass / "ui3" / "templates" / "flasgger"
    if _flasgger_tpl.exists():
        _template_dir = str(_flasgger_tpl)
    # flasgger 静态文件在 _MEIPASS/ui3/static/ 下
    _flasgger_static = _meipass / "ui3" / "static"
    if _flasgger_static.exists():
        _static_dir = str(_flasgger_static)

app = Flask(__name__, template_folder=_template_dir, static_folder=_static_dir, static_url_path="/flasgger_static")