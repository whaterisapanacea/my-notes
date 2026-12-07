"""sys_session 表访问。"""

from typing import Optional

from app.db import get_conn


def add(token: str, user_id: int, chuangJianShiJian: str,
        guoQiShiJian: float) -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO sys_session (token, yongHuId, chuangJianShiJian, "
            "guoQiShiJian) VALUES (?, ?, ?, ?)",
            (token, user_id, chuangJianShiJian, guoQiShiJian),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def get_by_token(token: str) -> Optional[dict]:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT id, token, yongHuId, chuangJianShiJian, "
            "guoQiShiJian FROM sys_session WHERE token = ?",
            (token,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def delete(session_id: int) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "DELETE FROM sys_session WHERE id = ?", (session_id,)
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def delete_by_user(user_id: int) -> int:
    """踢掉某账号的全部会话，改密码后强制重新登录。"""
    conn = get_conn()
    try:
        cur = conn.execute(
            "DELETE FROM sys_session WHERE yongHuId = ?", (user_id,)
        )
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()
