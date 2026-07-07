"""
PyInstaller 打包脚本
运行: python build_exe.py
"""
import os
import subprocess
import sys
from pathlib import Path
import flasgger

PROJECT_ROOT = Path(__file__).parent

# 获取 flasgger 模板路径
_flasgger_dir = Path(flasgger.__file__).parent
_flasgger_ui3_templates = _flasgger_dir / "ui3" / "templates"
_flasgger_ui3_static = _flasgger_dir / "ui3" / "static"

# 检查 data.db 是否存在
_data_db = PROJECT_ROOT / "data.db"
if not _data_db.exists():
    print("⚠ 警告: data.db 不存在! 请先运行 migrate_mysql_to_sqlite.py 迁移数据")

# PyInstaller 要求 --add-data 使用 : 分隔 SOURCE 和 DEST
# Windows 路径中有 : (如 D:\)，需要特殊处理：用 --add-data "SOURCE;DEST" 并配合 shell=True
_parts = [
    f'"{sys.executable}" -m PyInstaller',
    '--onefile',
    '--name', 'digtal_human',
]

# 如果 data.db 存在，加入打包
if _data_db.exists():
    _parts.append(f'"--add-data={_data_db};."')

_parts += [
    f'"--add-data=docs;docs"',
    f'"--add-data=templates;templates"',
    f'"--add-data=static;static"',
    # flasgger Swagger UI 模板（保留 ui3/templates/flasgger/ 目录结构）
    f'"--add-data={_flasgger_ui3_templates};ui3/templates"',
    # flasgger Swagger UI 静态文件（css/js 等）
    f'"--add-data={_flasgger_ui3_static};ui3/static"',
    '--collect-all', 'flasgger',
    '--hidden-import', 'flasgger',
    '--hidden-import', 'flasgger.ui3',
    '--hidden-import', 'flasgger.ui3.templates',
    '--hidden-import', 'mimetypes',
    '--hidden-import', 'yaml',
    '--hidden-import', 'openpyxl',
    '--hidden-import', 'flask_sqlalchemy',
    '--hidden-import', 'sqlalchemy.sql.default_comparator',
    '--clean',
    '--noconfirm',
    str(PROJECT_ROOT / "run.py"),
]

cmd_str = ' '.join(_parts)

print("开始打包...")
print(f"flasgger 路径: {_flasgger_dir}")
print(f"命令: {cmd_str}")
print("-" * 60)

result = subprocess.run(cmd_str, cwd=str(PROJECT_ROOT), shell=True)
sys.exit(result.returncode)
