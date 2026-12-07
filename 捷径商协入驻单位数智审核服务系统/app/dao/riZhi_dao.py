"""caoZuo_riZhi 操作日志表访问。"""

from typing import List

from app.db import get_conn


def add(caoZuoLeiXing: str, caoZuoRen: str, caoZuoRenId,
        guanLianBianHao: str, neiRong: str, caoZuoShiJian: str) -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO caoZuo_riZhi (caoZuoLeiXing, caoZuoRen, "
            "caoZuoRenId, guanLianBianHao, neiRong, caoZuoShiJian) "
            "VALUES (?,?,?,?,?,?)",
            (caoZuoLeiXing, caoZuoRen, caoZuoRenId, guanLianBianHao,
             neiRong, caoZuoShiJian),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def list_riZhi(guanLianBianHao: str = "", caoZuoLeiXing: str = "",
                caoZuoRen: str = "", kaishi: str = "", jieshu: str = "",
                ye: int = 1, da_xiao: int = 10) -> dict:
    where = []
    params = []
    if guanLianBianHao:
        where.append("guanLianBianHao = ?")
        params.append(guanLianBianHao)
    if caoZuoLeiXing:
        where.append("caoZuoLeiXing = ?")
        params.append(caoZuoLeiXing)
    if caoZuoRen:
        where.append("caoZuoRen LIKE ?")
        params.append(f"%{caoZuoRen}%")
    if kaishi:
        where.append("caoZuoShiJian >= ?")
        params.append(kaishi)
    if jieshu:
        where.append("caoZuoShiJian <= ?")
        params.append(jieshu + " 23:59:59")

    cond = ("WHERE " + " AND ".join(where)) if where else ""
    conn = get_conn()
    try:
        total = conn.execute(
            f"SELECT COUNT(*) AS c FROM caoZuo_riZhi {cond}", params
        ).fetchone()["c"]
        rows = conn.execute(
            f"SELECT * FROM caoZuo_riZhi {cond} ORDER BY id DESC "
            f"LIMIT ? OFFSET ?",
            params + [da_xiao, (ye - 1) * da_xiao],
        ).fetchall()
        return {"list": [dict(r) for r in rows], "total": total,
                "ye": ye, "daXiao": da_xiao}
    finally:
        conn.close()


def count_today() -> int:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM caoZuo_riZhi "
            "WHERE caoZuoShiJian LIKE "
            + "'____-__-__%'"
        ).fetchone()
        return row["c"]
    finally:
        conn.close()
