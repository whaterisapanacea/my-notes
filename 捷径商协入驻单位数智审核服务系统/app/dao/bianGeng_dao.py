"""bianGeng 表访问。"""

from typing import List, Optional

from app.db import get_conn


def add(dangAnId: int) -> List[dict]:
    """某档案的全部变更单，按提交时间倒序。"""
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT * FROM bianGeng WHERE dangAnId = ? "
            "ORDER BY id DESC", (dangAnId,)
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_bianGeng(id: int) -> Optional[dict]:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT * FROM bianGeng WHERE id = ?", (id,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def add_bianGeng(data: dict) -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO bianGeng (bianGengBianHao, dangAnId, "
            "danWeiMingCheng, bianGengZiDuan, jiuZhi, xinZhi, "
            "bianGengYuanYin, zhuangTai, tiJiaoRen, tiJiaoShiJian) "
            "VALUES (?,?,?,?,?,?,?,?,?,?)",
            (data["bianGengBianHao"], data["dangAnId"],
             data["danWeiMingCheng"], data["bianGengZiDuan"],
             data["jiuZhi"], data["xinZhi"], data["bianGengYuanYin"],
             data["zhuangTai"], data["tiJiaoRen"], data["tiJiaoShiJian"]),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def update_bianGeng(id: int, zhuangTai: str, shenHeRen: str,
                    shiJian: str) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE bianGeng SET zhuangTai = ?, shenHeRen = ?, "
            "shenHeShiJian = ? WHERE id = ? AND zhuangTai = 'daiShenHe'",
            (zhuangTai, shenHeRen, shiJian, id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def list_bianGeng(mingCheng: str = "", zhuangTai: str = "",
                  dangAnId: int = 0, ye: int = 1,
                  da_xiao: int = 10) -> dict:
    where = []
    params = []
    if mingCheng:
        where.append("danWeiMingCheng LIKE ?")
        params.append(f"%{mingCheng}%")
    if zhuangTai:
        where.append("zhuangTai = ?")
        params.append(zhuangTai)
    if dangAnId:
        where.append("dangAnId = ?")
        params.append(dangAnId)

    cond = ("WHERE " + " AND ".join(where)) if where else ""
    conn = get_conn()
    try:
        total = conn.execute(
            f"SELECT COUNT(*) AS c FROM bianGeng {cond}", params
        ).fetchone()["c"]
        rows = conn.execute(
            f"SELECT * FROM bianGeng {cond} ORDER BY id DESC "
            f"LIMIT ? OFFSET ?",
            params + [da_xiao, (ye - 1) * da_xiao],
        ).fetchall()
        return {"list": [dict(r) for r in rows], "total": total,
                "ye": ye, "daXiao": da_xiao}
    finally:
        conn.close()


def count_unread() -> int:
    """还没人审过的变更单数量。"""
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) AS c FROM bianGeng WHERE zhuangTai = 'daiShenHe'"
        ).fetchone()["c"]
    finally:
        conn.close()
