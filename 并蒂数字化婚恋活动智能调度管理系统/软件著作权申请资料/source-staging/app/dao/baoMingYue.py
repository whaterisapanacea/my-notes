# -*- coding: utf-8 -*-
"""按月报名汇总：每月报名数、审核通过数、到场数，月报复盘用。"""


def yue_bao_ming_hui_zong(conn):
    sql = ("SELECT substr(b.bao_ming_shijian, 1, 7) AS yue,"
           " COUNT(*) AS bao_ming_shu,"
           " SUM(CASE WHEN b.shen_he = 'tongguo' THEN 1 ELSE 0 END) AS tong_guo,"
           " (SELECT COUNT(DISTINCT q.bao_ming_id)"
           "  FROM qian_dao q JOIN bao_ming b2 ON b2.id = q.bao_ming_id"
           "  WHERE substr(b2.bao_ming_shijian, 1, 7) ="
           "  substr(b.bao_ming_shijian, 1, 7)) AS dao_chang"
           " FROM bao_ming b GROUP BY yue ORDER BY yue DESC LIMIT 24")
    rows = conn.execute(sql).fetchall()
    result = []
    for r in rows:
        bao = r["bao_ming_shu"] or 0
        guo = r["tong_guo"] or 0
        result.append({
            "yue": r["yue"],
            "bao_ming_shu": bao,
            "tong_guo": guo,
            "tong_guo_lv": round(guo * 100.0 / bao, 1) if bao else 0.0,
            "dao_chang": r["dao_chang"] or 0,
        })
    return result
