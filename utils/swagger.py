
import sys
from pathlib import Path
import yaml
from flasgger import Swagger


def _get_swagger_dir():
    """
    获取 Swagger YAML 文档目录。
    打包后 run.py 中已 os.chdir(sys._MEIPASS)，所以相对路径 docs/swagger 即可。
    开发环境下基于当前文件路径计算。
    """
    # 优先使用当前工作目录（打包后已被 run.py 切换到 _MEIPASS）
    cwd_path = Path.cwd() / "docs" / "swagger"
    if cwd_path.exists():
        return cwd_path
    # 开发环境回退
    return Path(__file__).parent.parent / "docs" / "swagger"


_SWAGGER_DIR = _get_swagger_dir()

_swagger = None


def get_swagger_dir():
    """返回 Swagger YAML 文档目录路径"""
    return _SWAGGER_DIR


def init_swagger():
    """初始化 Swagger，只需调用一次"""
    global _swagger
    if _swagger is not None:
        return _swagger

    # 延迟导入，避免循环依赖
    from routes.app import app

    swagger_config = {
        "headers": [],
        "specs": [
            {
                "endpoint": "apispec",
                "route": "/apispec.json",
                "rule_filter": lambda rule: True,
                "model_filter": lambda tag: True,
            }
        ],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/apidocs/"
    }

    # 加载公共 definitions
    with open(_SWAGGER_DIR / "definitions.yml", encoding="utf-8") as f:
        _definitions = yaml.safe_load(f)

    swagger_template = {
        "swagger": "2.0",
        "info": {
            "title": "数字人问答系统 API",
            "description": "数字人问答对话数据管理接口文档，支持文件上传、查询、修改、删除等操作。",
            "version": "1.0.0",
        },
        "basePath": "/",
        "schemes": ["http"],
        "tags": [
            {"name": "对话管理", "description": "问答对话数据的增删改查接口"},
        ],
        "definitions": _definitions.get("definitions", {}),
    }

    _swagger = Swagger(app, config=swagger_config, template=swagger_template)
    return _swagger