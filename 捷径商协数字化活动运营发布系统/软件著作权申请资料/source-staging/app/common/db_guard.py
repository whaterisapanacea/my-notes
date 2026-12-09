import sqlite3
import time

from app.db import DB_PATH


def connect():
    # SQLite 单写多读，写锁偶尔会撞上，重试几次比直接报错强
    last_error = None
    for _ in range(5):
        try:
            conn = sqlite3.connect(str(DB_PATH), timeout=3)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            return conn
        except sqlite3.OperationalError as exc:
            last_error = exc
            time.sleep(0.2)
    raise last_error


def read_query(sql, params=()):
    # 简单读查询的快捷方式，用完即关
    conn = connect()
    try:
        return conn.execute(sql, params).fetchall()
    finally:
        conn.close()


def write_query(sql, params=()):
    # 单条写语句的快捷方式，事务自动提交
    conn = connect()
    try:
        conn.execute(sql, params)
        conn.commit()
    finally:
        conn.close()
