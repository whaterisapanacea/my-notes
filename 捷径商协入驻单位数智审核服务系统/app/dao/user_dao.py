"""sys_user 表访问。"""

import time

import sqlite3
from typing import List, Optional

from app.common.bianHao import now_str
from app.db import get_conn

# 连续输错 5 次触发锁定，锁 30 秒，锁定期内每再错一次加 30 秒
LOGIN_MAX_FAIL = 5
LOGIN_LOCK_SECONDS = 30


def get_by_id(user_id: int) -> Optional[dict]:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT id, account, miMa, miMaSalt, xingMing, jiaoSe, "
            "zhuangTai, chuangJianShiJian FROM sys_user WHERE id = ?",
            (user_id,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_by_account(account: str) -> Optional[dict]:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT id, account, miMa, miMaSalt, xingMing, jiaoSe, "
            "zhuangTai, loginFailCount, loginLockedUntil, "
            "chuangJianShiJian FROM sys_user WHERE account = ?",
            (account,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_lock_until(user_id: int) -> float:
    """当前锁定到期时间戳，没锁返回 0。"""
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT loginLockedUntil AS u FROM sys_user WHERE id = ?",
            (user_id,),
        ).fetchone()
        return float(row["u"] or 0)
    finally:
        conn.close()


def extend_lock(user_id: int, seconds: int) -> float:
    """锁定期内再错一次：在现有到期时间上累加 seconds，不重置。"""
    conn = get_conn()
    try:
        now = time.time()
        row = conn.execute(
            "SELECT loginLockedUntil AS u FROM sys_user WHERE id = ?",
            (user_id,),
        ).fetchone()
        base = float(row["u"] or now)
        new_until = base + seconds
        conn.execute(
            "UPDATE sys_user SET loginLockedUntil = ? WHERE id = ?",
            (new_until, user_id),
        )
        conn.commit()
        return new_until
    finally:
        conn.close()


def count_by_role(role: str) -> int:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM sys_user WHERE jiaoSe = ? AND zhuangTai = 1",
            (role,),
        ).fetchone()
        return row["c"]
    finally:
        conn.close()


def list_users(account: str = "", xingMing: str = "",
               jiaoSe: str = "", zhuangTai: str = "",
               ye: int = 1, da_xiao: int = 10) -> dict:
    where = []
    params = []
    if account:
        where.append("account LIKE ?")
        params.append(f"%{account}%")
    if xingMing:
        where.append("xingMing LIKE ?")
        params.append(f"%{xingMing}%")
    if jiaoSe:
        where.append("jiaoSe = ?")
        params.append(jiaoSe)
    if zhuangTai != "":
        where.append("zhuangTai = ?")
        params.append(int(zhuangTai))

    cond = ("WHERE " + " AND ".join(where)) if where else ""
    conn = get_conn()
    try:
        total = conn.execute(
            f"SELECT COUNT(*) AS c FROM sys_user {cond}", params
        ).fetchone()["c"]
        rows = conn.execute(
            f"SELECT id, account, xingMing, jiaoSe, zhuangTai, "
            f"chuangJianShiJian, lastLoginTime FROM sys_user {cond} "
            f"ORDER BY id DESC LIMIT ? OFFSET ?",
            params + [da_xiao, (ye - 1) * da_xiao],
        ).fetchall()
        return {"list": [dict(r) for r in rows], "total": total,
                "ye": ye, "daXiao": da_xiao}
    finally:
        conn.close()


def add_user(account: str, miMa: str, salt: str, xingMing: str,
             jiaoSe: str, chuangJianShiJian: str) -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO sys_user (account, miMa, miMaSalt, xingMing, "
            "jiaoSe, zhuangTai, chuangJianShiJian) "
            "VALUES (?, ?, ?, ?, ?, 1, ?)",
            (account, miMa, salt, xingMing, jiaoSe, chuangJianShiJian),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def update_user(user_id: int, xingMing: str, jiaoSe: str,
                zhuangTai: int) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE sys_user SET xingMing = ?, jiaoSe = ?, zhuangTai = ? "
            "WHERE id = ?",
            (xingMing, jiaoSe, zhuangTai, user_id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def update_login_time(user_id: int) -> None:
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE sys_user SET lastLoginTime = ? WHERE id = ?",
            (now_str(), user_id),
        )
        conn.commit()
    finally:
        conn.close()


def get_fail_count(user_id: int) -> int:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT loginFailCount AS c FROM sys_user WHERE id = ?",
            (user_id,),
        ).fetchone()
        return row["c"] if row else 0
    finally:
        conn.close()


def add_fail_count(user_id: int) -> int:
    """失败次数 +1；达到 5 次起按次数累计锁定时长，每次 30 秒。"""
    conn = get_conn()
    try:
        now = time.time()
        row = conn.execute(
            "SELECT loginFailCount AS c FROM sys_user WHERE id = ?",
            (user_id,),
        ).fetchone()
        count = (row["c"] or 0) + 1
        locked_until = 0
        if count >= LOGIN_MAX_FAIL:
            # 第 5 次锁 30 秒，之后每错一次再加 30 秒
            over = count - LOGIN_MAX_FAIL
            locked_until = now + LOGIN_LOCK_SECONDS * (over + 1)
        conn.execute(
            "UPDATE sys_user SET loginFailCount = ?, "
            "loginLockedUntil = ? WHERE id = ?",
            (count, locked_until, user_id),
        )
        conn.commit()
        return count
    finally:
        conn.close()


def reset_fail_count(user_id: int) -> None:
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE sys_user SET loginFailCount = 0 WHERE id = ?",
            (user_id,)
        )
        conn.commit()
    finally:
        conn.close()


def update_account(user_id: int, account: str) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE sys_user SET account = ? WHERE id = ?", (account, user_id)
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def update_password(user_id: int, miMa: str, salt: str) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE sys_user SET miMa = ?, miMaSalt = ? WHERE id = ?",
            (miMa, salt, user_id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def delete_user(user_id: int) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute("DELETE FROM sys_user WHERE id = ?", (user_id,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def all_accounts() -> List[str]:
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT account FROM sys_user ORDER BY id"
        ).fetchall()
        return [r["account"] for r in rows]
    finally:
        conn.close()
