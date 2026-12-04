import sqlite3
import sys
from pathlib import Path

if getattr(sys, "frozen", False):
    # PyInstaller 打包：schema.sql / data.sql / static 随包放在解包目录
    BASE_DIR = Path(sys._MEIPASS)
    SQL_DIR = BASE_DIR
    # 数据文件要写到 exe 同级目录，避免重启后临时解包目录被清掉丢数据
    EXE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent
    # 开发模式：schema.sql / data.sql 在项目根，app/ 的上一级
    SQL_DIR = BASE_DIR.parent
    EXE_DIR = BASE_DIR.parent

DB_FILE = EXE_DIR / "data" / "app.db"


def get_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    # 数据目录不存在就先建，SQLite 文件随应用自动生成
    data_dir = EXE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    conn = get_conn()
    try:
        schema = (SQL_DIR / "schema.sql").read_text(encoding="utf-8")
        conn.executescript(schema)
        data_sql = (SQL_DIR / "data.sql").read_text(encoding="utf-8")
        conn.executescript(data_sql)
        conn.commit()
    finally:
        conn.close()
