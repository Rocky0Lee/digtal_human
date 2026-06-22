# 解决模块找不到问题（必须放在最顶部）
import sys
import os
from pathlib import Path

# 添加项目根目录到 sys.path
sys.path.append(str(Path(__file__).parent))

# PyInstaller 打包后，data 文件被解压到 sys._MEIPASS
# 需要切换到该目录以确保相对路径正确
if getattr(sys, 'frozen', False):
    os.chdir(sys._MEIPASS)

from routes.function_router import app

if __name__ == "__main__":
    from client.db_client import db

    # 自动建表（确保表存在）
    with app.app_context():
        db.create_all()

    # 打包后不开启 debug 模式
    is_frozen = getattr(sys, 'frozen', False)
    app.run(host="0.0.0.0", port=4413, debug=not is_frozen)
