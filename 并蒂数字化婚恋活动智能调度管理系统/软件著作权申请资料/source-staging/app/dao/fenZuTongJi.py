# -*- coding: utf-8 -*-
"""分组维度的统计：各组人数、男女比例、满员情况。"""


def fen_zu_fen_bu(conn, shu_ying_id=None):
    """某个专场或活动下的分组情况：人数、男女、占比。"""
    sql = ("SELECT fz.id, fz.ming_cheng,"
           " SUM(CASE WHEN b.xing_bie = 'nan' THEN 1 ELSE 0 END) AS nan_shu,"
           " SUM(CASE WHEN b.xing_bie = 'nv' THEN 1 ELSE 0 END) AS nv_shu"
           " FROM fen_zu fz"
           " LEFT JOIN bao_ming b ON b.fen_zu_id = fz.id"
           " WHERE 1 = 1")
    params = []
    if shu_ying_id:
        sql += " AND fz.shu_ying_id = ?"
        params.append(shu_ying_id)
    sql += " GROUP BY fz.id ORDER BY fz.id DESC"
    rows = conn.execute(sql, params).fetchall()
    result = []
    for r in rows:
        nan = r["nan_shu"] or 0
        nv = r["nv_shu"] or 0
        total = nan + nv
        result.append({
            "id": r["id"],
            "ming_cheng": r["ming_cheng"],
            "nan_shu": nan,
            "nv_shu": nv,
            "ren_shu": total,
            "nan_bi": round(nan * 100.0 / total, 1) if total else 0.0,
            "nv_bi": round(nv * 100.0 / total, 1) if total else 0.0,
        })
    return result


def man_yuan_qing_kuang(conn, shu_ying_id):
    """分组满员情况：容量用掉多少，一眼看哪些组快满了。"""
    sql = ("SELECT fz.id, fz.ming_cheng, fz.rong_e,"
           " COUNT(b.id) AS ren_shu"
           " FROM fen_zu fz"
           " LEFT JOIN bao_ming b ON b.fen_zu_id = fz.id"
           " WHERE fz.shu_ying_id = ?"
           " GROUP BY fz.id ORDER BY ren_shu DESC")
    rows = conn.execute(sql, [shu_ying_id]).fetchall()
    result = []
    for r in rows:
        rong = r["rong_e"] or 0
        ren = r["ren_shu"] or 0
        result.append({
            "id": r["id"],
            "ming_cheng": r["ming_cheng"],
            "rong_e": rong,
            "ren_shu": ren,
            "yong_lve": round(ren * 100.0 / rong, 1) if rong else 0.0,
        })
    return result


def cheng_yuan_shen_he_fenBu(conn, fz_id):
    """组内人员的审核状态分布，分组管理用。"""
    sql = ("SELECT b.shen_he, COUNT(*) AS n"
           " FROM bao_ming b WHERE b.fen_zu_id = ?"
           " GROUP BY b.shen_he")
    rows = conn.execute(sql, [fz_id]).fetchall()
    return {r["shen_he"]: r["n"] for r in rows}
