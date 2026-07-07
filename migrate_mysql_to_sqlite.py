"""
MySQL → SQLite 数据迁移脚本
将 MySQL 中的表结构和数据导出到 SQLite 的 data.db 文件

前置条件：pip install pymysql
运行: python migrate_mysql_to_sqlite.py
"""
import os
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
SQLITE_DB = PROJECT_ROOT / "data.db"

# 不导入 function_router（避免 init_db 重复注册问题），直接读取配置
from config.db_config import db_config, table_name


def migrate():
    """从 MySQL 迁移数据到 SQLite"""
    import pymysql

    mysql_cfg = db_config
    print(f"连接 MySQL: {mysql_cfg['host']}:{mysql_cfg['port']}/{mysql_cfg['database']}")

    conn = pymysql.connect(
        host=mysql_cfg['host'],
        port=mysql_cfg['port'],
        user=mysql_cfg['user'],
        password=mysql_cfg['password'],
        database=mysql_cfg['database'],
        charset='utf8mb4',
    )

    table = table_name['conversation_table']

    # 1. 读取 MySQL 中的表数据
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"SELECT id, question, answer, file_name, file_type, delete_flag, created_at "
                f"FROM `{table}`"
            )
            rows = cursor.fetchall()
    except pymysql.err.ProgrammingError:
        # 兼容没有 created_at 字段的旧表
        with conn.cursor() as cursor:
            cursor.execute(
                f"SELECT id, question, answer, file_name, file_type, delete_flag "
                f"FROM `{table}`"
            )
            rows = cursor.fetchall()
            rows = [row + (None,) for row in rows]

    conn.close()
    print(f"从 MySQL 读取到 {len(rows)} 条记录")

    # 2. 创建 SQLite 数据库和表结构
    if SQLITE_DB.exists():
        os.remove(SQLITE_DB)
        print("已删除旧的 data.db")

    sqlite_conn = sqlite3.connect(str(SQLITE_DB))
    sqlite_conn.execute("""
        CREATE TABLE dh_conversation (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            file_name VARCHAR(255),
            file_type SMALLINT DEFAULT 0,
            delete_flag SMALLINT DEFAULT 0,
            created_at DATETIME
        )
    """)
    print("SQLite 表结构已创建")

    # 3. 写入数据
    sqlite_conn.executemany(
        "INSERT INTO dh_conversation (id, question, answer, file_name, file_type, delete_flag, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        rows,
    )
    sqlite_conn.commit()
    sqlite_conn.close()

    # 输出结果
    print(f"迁移完成! data.db 大小: {SQLITE_DB.stat().st_size / 1024:.1f} KB")
    print(f"文件位置: {SQLITE_DB}")


if __name__ == "__main__":
    migrate()
