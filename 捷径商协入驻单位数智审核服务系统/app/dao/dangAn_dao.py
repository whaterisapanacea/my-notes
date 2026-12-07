"""dangAn 表访问。"""

import json
from typing import List, Optional

from app.db import get_conn


def get_dangAn(dangAn_id: int) -> Optional[dict]:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT * FROM dangAn WHERE id = ?", (dangAn_id,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_by_daima(daima: str) -> Optional[dict]:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT * FROM dangAn WHERE tongYiSheHuiXinYongDaiMa = ?",
            (daima,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def add_dangAn(data: dict) -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO dangAn (dangAnBianHao, danWeiMingCheng, "
            "tongYiSheHuiXinYongDaiMa, zhuTiLeiXing, hangYe, "
            "guiShuDi, lianXiRen, lianXiDianHua, youXiang, "
            "danWeiJieShao, zhuangTai, guiDangShiJian, "
            "guanLianDengJiId) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (data["dangAnBianHao"], data["danWeiMingCheng"], data["daima"],
             data["zhuTiLeiXing"], data["hangYe"], data["guiShuDi"],
             data["lianXiRen"], data["lianXiDianHua"], data["youXiang"],
             data["danWeiJieShao"], data["zhuangTai"],
             data["guiDangShiJian"], data["guanLianDengJiId"]),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def update_dangAn(dangAn_id: int, data: dict) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE dangAn SET danWeiMingCheng = ?, "
            "tongYiSheHuiXinYongDaiMa = ?, zhuTiLeiXing = ?, "
            "hangYe = ?, guiShuDi = ?, lianXiRen = ?, "
            "lianXiDianHua = ?, youXiang = ?, danWeiJieShao = ? "
            "WHERE id = ?",
            (data["danWeiMingCheng"], data["daima"], data["zhuTiLeiXing"],
             data["hangYe"], data["guiShuDi"], data["lianXiRen"],
             data["lianXiDianHua"], data["youXiang"],
             data["danWeiJieShao"], dangAn_id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def update_dangAn_fields(dangAn_id: int, data: dict) -> bool:
    """按字段名更新单个或多个列，值传 None 表示不动该列。"""
    sets = []
    params = []
    for key, value in data.items():
        if value is None:
            continue
        sets.append(f"{key} = ?")
        params.append(value)
    if not sets:
        return False
    params.append(dangAn_id)
    conn = get_conn()
    try:
        cur = conn.execute(
            f"UPDATE dangAn SET {', '.join(sets)} WHERE id = ?", params
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def tingYong_dangAn(dangAn_id: int) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE dangAn SET zhuangTai = 'yiTingYong' "
            "WHERE id = ? AND zhuangTai = 'yiRuCun'",
            (dangAn_id,),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def huifu_dangAn(dangAn_id: int) -> bool:
    """停用后重新启用。"""
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE dangAn SET zhuangTai = 'yiRuCun' "
            "WHERE id = ? AND zhuangTai = 'yiTingYong'",
            (dangAn_id,),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def delete_dangAn(dangAn_id: int) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "DELETE FROM dangAn WHERE id = ? AND zhuangTai = 'yiTingYong'",
            (dangAn_id,),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def list_dangAn(mingCheng: str = "", daima: str = "", leixing: str = "",
                hangYe: str = "", diFang: str = "", zhuangTai: str = "",
                kaishi: str = "", jieshu: str = "",
                ye: int = 1, da_xiao: int = 10) -> dict:
    where = []
    params = []
    if mingCheng:
        where.append("danWeiMingCheng LIKE ?")
        params.append(f"%{mingCheng}%")
    if daima:
        where.append("tongYiSheHuiXinYongDaiMa LIKE ?")
        params.append(f"%{daima}%")
    if leixing:
        where.append("zhuTiLeiXing = ?")
        params.append(leixing)
    if hangYe:
        where.append("hangYe = ?")
        params.append(hangYe)
    if diFang:
        where.append("guiShuDi = ?")
        params.append(diFang)
    if zhuangTai:
        where.append("zhuangTai = ?")
        params.append(zhuangTai)
    if kaishi:
        where.append("guiDangShiJian >= ?")
        params.append(kaishi)
    if jieshu:
        where.append("guiDangShiJian <= ?")
        params.append(jieshu + " 23:59:59")

    cond = ("WHERE " + " AND ".join(where)) if where else ""
    conn = get_conn()
    try:
        total = conn.execute(
            f"SELECT COUNT(*) AS c FROM dangAn {cond}", params
        ).fetchone()["c"]
        rows = conn.execute(
            f"SELECT * FROM dangAn {cond} ORDER BY id DESC "
            f"LIMIT ? OFFSET ?",
            params + [da_xiao, (ye - 1) * da_xiao],
        ).fetchall()
        return {"list": [dict(r) for r in rows], "total": total,
                "ye": ye, "daXiao": da_xiao}
    finally:
        conn.close()


def count_all() -> int:
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) AS c FROM dangAn WHERE zhuangTai = 'yiRuCun'"
        ).fetchone()["c"]
    finally:
        conn.close()


def count_by_hangYe() -> List[dict]:
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT hangYe AS name, COUNT(*) AS value FROM dangAn "
            "WHERE zhuangTai = 'yiRuCun' GROUP BY hangYe "
            "ORDER BY value DESC"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def count_by_diFang() -> List[dict]:
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT guiShuDi AS name, COUNT(*) AS value FROM dangAn "
            "WHERE zhuangTai = 'yiRuCun' GROUP BY guiShuDi "
            "ORDER BY value DESC"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def count_by_zhuangTai() -> List[dict]:
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT zhuangTai AS name, COUNT(*) AS value FROM dangAn "
            "GROUP BY zhuangTai"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def count_by_leixing() -> List[dict]:
    """按主体类型统计入驻数，给看板用。"""
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT zhuTiLeiXing AS name, COUNT(*) AS value FROM dangAn "
            "WHERE zhuangTai = 'yiRuCun' GROUP BY zhuTiLeiXing"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def count_this_month() -> int:
    """本月新归档的档案数。"""
    import datetime
    conn = get_conn()
    try:
        now = datetime.datetime.now()
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM dangAn "
            "WHERE zhuangTai = 'yiRuCun' "
            "AND substr(guiDangShiJian, 1, 7) = ?",
            (now.strftime("%Y-%m"),),
        ).fetchone()
        return row["c"]
    finally:
        conn.close()


def count_this_quarter() -> int:
    """本季度累计归档数。"""
    import datetime
    conn = get_conn()
    try:
        now = datetime.datetime.now()
        start = (now.month - 1) // 3 * 3 + 1
        keys = []
        for m in range(start, start + 3):
            keys.append(f"{now.year}-{m:02d}")
        placeholders = ",".join("?" * len(keys))
        row = conn.execute(
            f"SELECT COUNT(*) AS c FROM dangAn "
            f"WHERE zhuangTai = 'yiRuCun' "
            f"AND substr(guiDangShiJian, 1, 7) IN ({placeholders})",
            keys,
        ).fetchone()
        return row["c"]
    finally:
        conn.close()


def count_by_month(months: int = 6) -> List[dict]:
    """近 N 个月每月归档数，看板趋势用。"""
    import datetime
    conn = get_conn()
    try:
        now = datetime.datetime.now()
        rows = []
        for i in range(months - 1, -1, -1):
            d = now.month - i
            year = now.year
            while d <= 0:
                d += 12
                year -= 1
            key = f"{year}-{d:02d}"
            row = conn.execute(
                "SELECT COUNT(*) AS c FROM dangAn "
                "WHERE zhuangTai = 'yiRuCun' "
                "AND substr(guiDangShiJian, 1, 7) = ?",
                (key,),
            ).fetchone()
            rows.append({"month": key, "value": row["c"]})
        return rows
    finally:
        conn.close()


def count_new_this_month() -> int:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM dangAn "
            "WHERE zhuangTai = 'yiRuCun' "
            "AND guiDangShiJian LIKE '____-__-__%'"
        ).fetchone()
        # 再按当月过滤，逻辑在 service 里做，这里只取总数也行
        return row["c"]
    finally:
        conn.close()


def all_for_export(mingCheng: str = "", daima: str = "", leixing: str = "",
                   hangYe: str = "", diFang: str = "",
                   zhuangTai: str = "", kaishi: str = "",
                   jieshu: str = "") -> List[dict]:
    """台账导出用，不带分页，一次取全；支持归档时间段。"""
    where = []
    params = []
    if mingCheng:
        where.append("danWeiMingCheng LIKE ?")
        params.append(f"%{mingCheng}%")
    if daima:
        where.append("tongYiSheHuiXinYongDaiMa LIKE ?")
        params.append(f"%{daima}%")
    if leixing:
        where.append("zhuTiLeiXing = ?")
        params.append(leixing)
    if hangYe:
        where.append("hangYe = ?")
        params.append(hangYe)
    if diFang:
        where.append("guiShuDi = ?")
        params.append(diFang)
    if zhuangTai:
        where.append("zhuangTai = ?")
        params.append(zhuangTai)
    if kaishi:
        where.append("guiDangShiJian >= ?")
        params.append(kaishi)
    if jieshu:
        where.append("guiDangShiJian <= ?")
        params.append(jieshu + " 23:59:59")

    cond = ("WHERE " + " AND ".join(where)) if where else ""
    conn = get_conn()
    try:
        rows = conn.execute(
            f"SELECT * FROM dangAn {cond} ORDER BY guiDangShiJian DESC"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()
