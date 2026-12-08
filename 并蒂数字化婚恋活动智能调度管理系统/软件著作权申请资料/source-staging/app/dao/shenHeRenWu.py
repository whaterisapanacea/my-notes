# -*- coding: utf-8 -*-
"""审核工作量统计：每天审了多少条，通过率如何，管理岗考核用。"""


def shen_he_ren_wu(conn, kai_shi="", jie_shu=""):
    """按天汇总审核量与通过量。"""
    sql = ("SELECT substr(b.bao_ming_shijian, 1, 10) AS ri,"
           " COUNT(*) AS yi_shen_he,"
           " SUM(CASE WHEN b.shen_he = 'tongguo' THEN 1 ELSE 0 END) AS tong_guo"
           " FROM bao_ming b"
           " WHERE b.shen_he != 'daishenhe'")
    params = []
    if kai_shi:
        sql += " AND b.bao_ming_shijian >= ?"
        params.append(kai_shi)
    if jie_shu:
        sql += " AND b.bao_ming_shijian <= ?"
        params.append(jie_shu)
    sql += " GROUP BY ri ORDER BY ri DESC LIMIT 31"
    rows = conn.execute(sql, params).fetchall()
    result = []
    for r in rows:
        yi_shen = r["yi_shen_he"] or 0
        guo = r["tong_guo"] or 0
        result.append({
            "ri": r["ri"],
            "yi_shen_he": yi_shen,
            "tong_guo": guo,
            "tong_guo_lv": round(guo * 100.0 / yi_shen, 1) if yi_shen else 0.0,
        })
    return result
