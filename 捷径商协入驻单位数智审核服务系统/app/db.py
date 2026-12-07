"""SQLite 连接与初始化：启动时执行 schema.sql 与 data.sql。"""

import sqlite3
import sys
from pathlib import Path

from fastapi import HTTPException

# 数据目录：打包后放 exe 同级 data/，开发时取项目根 data/
if getattr(sys, "frozen", False):
    _BASE = Path(sys.executable).resolve().parent
    # PyInstaller 解包目录，schema/data 随包打入时从这里读
    _BUNDLE = Path(getattr(sys, "_MEIPASS", ""))
else:
    _BASE = Path(__file__).resolve().parent.parent
    _BUNDLE = None

DATA_DIR = _BASE / "data"
DB_FILE = DATA_DIR / "app.db"
UPLOAD_DIR = DATA_DIR / "uploads"


def _data_dir_ok():
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        test_file = DATA_DIR / ".write_test"
        test_file.write_text("ok", encoding="utf-8")
        test_file.unlink()
        return True
    except OSError:
        return False


def get_conn():
    if not _data_dir_ok():
        raise HTTPException(status_code=500, detail="数据目录不可写，请检查 data 目录权限")
    conn = sqlite3.connect(str(DB_FILE), timeout=10)
    conn.row_factory = sqlite3.Row
    # WAL 模式：多页面并发读写不容易撞锁，本地系统开着浏览器刷新列表很频繁
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


class using_conn:
    """with using_conn() as conn: 用法，省得每个 dao 写 try/finally。"""

    def __enter__(self):
        self.conn = get_conn()
        return self.conn

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.conn.close()
        return False


def init_db():
    """首次启动建表并灌初始数据，重启不重复插入。"""
    if not _data_dir_ok():
        raise RuntimeError("数据目录不可写")
    # exe 同级优先（可覆盖），找不到再读打进包里的脚本
    for base in ([_BASE] + ([_BUNDLE] if _BUNDLE else [])):
        schema = base / "schema.sql"
        data = base / "data.sql"
        if schema.exists() and data.exists():
            break
    else:
        raise RuntimeError("找不到 schema.sql / data.sql，请把脚本放 exe 同级")
    conn = get_conn()
    try:
        conn.executescript(schema.read_text(encoding="utf-8"))
        # 老库升级：补登录相关列，SQLite 加列要单独执行
        cols = {r["name"] for r in conn.execute(
            "PRAGMA table_info(sys_user)")}
        if "lastLoginTime" not in cols:
            conn.execute(
                "ALTER TABLE sys_user ADD COLUMN lastLoginTime TEXT")
        if "loginFailCount" not in cols:
            conn.execute(
                "ALTER TABLE sys_user ADD COLUMN loginFailCount "
                "INTEGER NOT NULL DEFAULT 0")
        if "loginLockedUntil" not in cols:
            conn.execute(
                "ALTER TABLE sys_user ADD COLUMN loginLockedUntil REAL")
        # 示例数据只在空库时灌一次，避免每次启动把审核时间线、操作日志重复写一遍
        has_data = conn.execute(
            "SELECT COUNT(*) AS c FROM dengji_dan").fetchone()["c"] > 0
        if not has_data:
            conn.executescript(data.read_text(encoding="utf-8"))
        conn.commit()
    finally:
        conn.close()
