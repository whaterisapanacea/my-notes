import sqlite3
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _resource_root():
    # PyInstaller 打包后 schema.sql/data.sql 在临时解包目录里
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return BASE_DIR


def _data_root():
    # exe 所在目录（打包后）；源码运行时是项目根
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return BASE_DIR


SCHEMA_SQL = _resource_root() / "schema.sql"
DATA_SQL = _resource_root() / "data.sql"
# 数据库放 exe 同级的 data 目录，别写进临时解包目录
DATA_DIR = _data_root() / "data"
DB_PATH = DATA_DIR / "app.db"


def get_conn():
    # onefile 首次解包时文件系统偶发延迟，连不上重试几次
    last_error = None
    for _ in range(5):
        try:
            conn = sqlite3.connect(str(DB_PATH), timeout=5)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            return conn
        except sqlite3.OperationalError as exc:
            last_error = exc
            time.sleep(0.5)
    raise last_error


def init_db():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    # 目录建完再确认一次可写，避免 onefile 启动期的文件系统竞态
    probe = DATA_DIR / ".wtest"
    probe.write_text("ok", encoding="utf-8")
    probe.unlink(missing_ok=True)
    first_time = not DB_PATH.exists()
    conn = get_conn()
    try:
        conn.executescript(SCHEMA_SQL.read_text(encoding="utf-8"))
        # 数据文件不存在才灌初始数据；已经有的库不重复插
        if first_time:
            conn.executescript(DATA_SQL.read_text(encoding="utf-8"))
        conn.commit()
    finally:
        conn.close()
