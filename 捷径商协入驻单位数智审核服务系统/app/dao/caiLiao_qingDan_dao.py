"""材料清单模板表访问：归档前按清单核对必传材料。"""

from typing import List, Optional

from app.db import get_conn


def list_qingDan(zhuTiLeiXing: str = "") -> List[dict]:
    conn = get_conn()
    try:
        if zhuTiLeiXing:
            rows = conn.execute(
                "SELECT * FROM caiLiao_qingDan WHERE zhuTiLeiXing = ? "
                "ORDER BY biXiao DESC, id", (zhuTiLeiXing,)
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM caiLiao_qingDan ORDER BY zhuTiLeiXing, "
                "biXiao DESC, id"
            ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def add_qingDan(zhuTiLeiXing: str, leiXing: str, leiXingMingCheng: str,
                biXiao: int, beiZhu: str = "") -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO caiLiao_qingDan (zhuTiLeiXing, leiXing, "
            "leiXingMingCheng, biXiao, beiZhu) VALUES (?, ?, ?, ?, ?)",
            (zhuTiLeiXing, leiXing, leiXingMingCheng, biXiao, beiZhu),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def update_qingDan(id: int, leiXing: str, leiXingMingCheng: str,
                   biXiao: int, beiZhu: str = "") -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE caiLiao_qingDan SET leiXing = ?, "
            "leiXingMingCheng = ?, biXiao = ?, beiZhu = ? WHERE id = ?",
            (leiXing, leiXingMingCheng, biXiao, beiZhu, id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def delete_qingDan(id: int) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "DELETE FROM caiLiao_qingDan WHERE id = ?", (id,)
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def missing_required(dengji_id: int, zhuTiLeiXing: str) -> List[dict]:
    """按清单返回还没传的必要材料，用于归档前校验与前端提示。"""
    qingDan = list_qingDan(zhuTiLeiXing)
    if not qingDan:
        return []
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT wenJianLeiXING AS leiXing FROM dengji_wenJian "
            "WHERE dengjiId = ?", (dengji_id,)
        ).fetchall()
        uploaded = {r["leiXing"] for r in rows}
        missing = []
        for q in qingDan:
            if q["biXiao"] == 1 and q["leiXing"] not in uploaded:
                missing.append(q)
        return missing
    finally:
        conn.close()
