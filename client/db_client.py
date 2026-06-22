import sys
from pathlib import Path

from flask_sqlalchemy import SQLAlchemy


def _get_db_path():
    """获取数据库文件路径，优先放在 exe 同目录，开发时放在项目根目录"""
    if getattr(sys, 'frozen', False):
        base_dir = Path(sys.executable).parent
    else:
        base_dir = Path(__file__).parent.parent
    return str(base_dir / "data.db")


# 先创建 db 实例（不绑定 app）
db = SQLAlchemy()


def init_db(app=None):
    """初始化数据库，绑定 app 并配置"""
    if app is None:
        from routes.app import app
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{_get_db_path()}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ECHO'] = False
    db.init_app(app)
    return db


def get_client():
    return db