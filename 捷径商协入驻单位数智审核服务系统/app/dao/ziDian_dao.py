"""行业、地区两张字典表访问。"""

from typing import List, Optional

from app.db import get_conn


# ---------- 行业 ----------

def list_hangYe() -> List[dict]:
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT * FROM ziDian_hangYe ORDER BY xuHao, id"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def add_hangYe(mingCheng: str, xuHao: int, beiZhu: str = "") -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO ziDian_hangYe (hangYeMingCheng, xuHao, beiZhu) "
            "VALUES (?, ?, ?)",
            (mingCheng, xuHao, beiZhu),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def update_hangYe(item_id: int, mingCheng: str, beiZhu: str) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE ziDian_hangYe SET hangYeMingCheng = ?, beiZhu = ? "
            "WHERE id = ?",
            (mingCheng, beiZhu, item_id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def update_xuHao(item_id: int, xuHao: int) -> bool:
    """字典项排序号调整，前端上下移动用。"""
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE ziDian_hangYe SET xuHao = ? WHERE id = ?",
            (xuHao, item_id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def delete_hangYe(item_id: int) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "DELETE FROM ziDian_hangYe WHERE id = ?", (item_id,)
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def hangYe_used_count(mingCheng: str) -> int:
    """被档案引用的行业不能删。"""
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM dangAn WHERE hangYe = ?",
            (mingCheng,),
        ).fetchone()
        return row["c"]
    finally:
        conn.close()


def hangYe_used_count_dengji(mingCheng: str) -> int:
    """被在办申请引用的行业不能删。"""
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM dengji_dan "
            "WHERE hangYe = ? AND zhuangTai IN ('daiShenHe', "
            "'shenHeZhong')",
            (mingCheng,),
        ).fetchone()
        return row["c"]
    finally:
        conn.close()


# ---------- 地区 ----------

def list_diFang() -> List[dict]:
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT * FROM ziDian_diFang ORDER BY shengFen, xuHao, id"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def add_diFang(mingCheng: str, shengFen: str, shiXian: str,
               xuHao: int, beiZhu: str = "") -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO ziDian_diFang (diFangMingCheng, shengFen, "
            "shiXian, xuHao, beiZhu) VALUES (?, ?, ?, ?, ?)",
            (mingCheng, shengFen, shiXian, xuHao, beiZhu),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def update_diFang(item_id: int, mingCheng: str, shengFen: str,
                  shiXian: str, beiZhu: str) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE ziDian_diFang SET diFangMingCheng = ?, shengFen = ?, "
            "shiXian = ?, beiZhu = ? WHERE id = ?",
            (mingCheng, shengFen, shiXian, beiZhu, item_id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def delete_diFang(item_id: int) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "DELETE FROM ziDian_diFang WHERE id = ?", (item_id,)
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def update_diFang_xuHao(item_id: int, xuHao: int) -> bool:
    """地区字典排序号调整。"""
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE ziDian_diFang SET xuHao = ? WHERE id = ?",
            (xuHao, item_id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def diFang_used_count(mingCheng: str) -> int:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM dangAn WHERE guiShuDi = ?",
            (mingCheng,),
        ).fetchone()
        return row["c"]
    finally:
        conn.close()
