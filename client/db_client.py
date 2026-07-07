import sys
from pathlib import Path

from flask_sqlalchemy import SQLAlchemy


def _get_db_path():
    """
    获取数据库文件路径
    优先级：exe 同目录（外部可写） > _MEIPASS（内置） > 项目根目录（开发）
    """
    if getattr(sys, 'frozen', False):
        # 打包模式：优先使用 exe 同目录的外部 data.db（可写）
        external_db = Path(sys.executable).parent / "data.db"
        if external_db.exists():
            return str(external_db)
        # 否则使用打包内置的 data.db（只读副本）
        builtin_db = Path(sys._MEIPASS) / "data.db"
        if builtin_db.exists():
            return str(builtin_db)
        # 都没有则回退到外部路径（会自动创建新库）
        return str(external_db)
    else:
        # 开发模式
        return str(Path(__file__).parent.parent / "data.db")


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