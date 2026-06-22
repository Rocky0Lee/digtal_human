"""
PyInstaller 打包脚本
运行: python build_exe.py
"""
import subprocess
import sys
from pathlib import Path
import flasgger

PROJECT_ROOT = Path(__file__).parent

# 获取 flasgger 模板路径
_flasgger_dir = Path(flasgger.__file__).parent
_flasgger_templates = _flasgger_dir / "ui3" / "templates"

# 构建 PyInstaller 命令
cmd = [
    sys.executable, "-m", "PyInstaller",
    "--onefile",                          # 打包成单个 exe
    "--name", "digtal_human",             # exe 文件名
    "--add-data", f"docs{Path.pathsep}docs",           # Swagger YAML 文档
    "--add-data", f"templates{Path.pathsep}templates",  # 模板目录（预留）
    "--add-data", f"static{Path.pathsep}static",        # 静态文件目录（预留）
    # flasgger Swagger UI 模板
    "--add-data", f"{_flasgger_templates}{Path.pathsep}flasgger{Path.pathsep}ui3{Path.pathsep}templates",
    "--collect-all", "flasgger",          # 收集 flasgger 所有文件
    "--hidden-import", "flasgger",
    "--hidden-import", "flasgger.ui3",
    "--hidden-import", "flasgger.ui3.templates",
    "--hidden-import", "mimetypes",
    "--hidden-import", "yaml",
    "--hidden-import", "openpyxl",
    "--hidden-import", "flask_sqlalchemy",
    "--hidden-import", "sqlalchemy.sql.default_comparator",
    "--clean",
    "--noconfirm",
    str(PROJECT_ROOT / "run.py"),
]

print("开始打包...")
print(f"flasgger 路径: {_flasgger_dir}")
print(f"命令: {' '.join(cmd)}")
print("-" * 60)

result = subprocess.run(cmd, cwd=str(PROJECT_ROOT))
sys.exit(result.returncode)
