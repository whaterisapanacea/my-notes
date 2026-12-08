# -*- coding: utf-8 -*-
"""SQLite 连接与启动初始化。"""
import os
import sqlite3

from fastapi import Request

# PyInstaller 打包后数据文件要落在 exe 同级目录，不能写进临时解包目录
if getattr(__import__("sys"), "frozen", False):
    BASE_DIR = os.path.dirname(__import__("sys").executable)
else:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "app.db")
SCHEMA_SQL = os.path.join(BASE_DIR, "schema.sql")
DATA_SQL = os.path.join(BASE_DIR, "data.sql")


def ensure_data_dir():
    if not os.path.isdir(DATA_DIR):
        os.makedirs(DATA_DIR)


def get_conn():
    ensure_data_dir()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _find_sql(filename):
    """打包后脚本在 PyInstaller 解包目录，源码目录在 exe 同级，两处都找一遍。"""
    import sys
    candidates = []
    if getattr(sys, "frozen", False):
        candidates.append(os.path.join(getattr(sys, "_MEIPASS", ""), filename))
    candidates.append(os.path.join(BASE_DIR, filename))
    for path in candidates:
        if os.path.isfile(path):
            return path
    return candidates[0]


def init_db():
    ensure_data_dir()
    conn = get_conn()
    try:
        with open(_find_sql("schema.sql"), "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        with open(_find_sql("data.sql"), "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        conn.commit()
    finally:
        conn.close()


def get_db(request: Request):
    """路由层直接调用：拿一个连接，用完自己 close。"""
    return get_conn()
