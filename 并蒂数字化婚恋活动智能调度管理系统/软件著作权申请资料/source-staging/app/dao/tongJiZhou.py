# -*- coding: utf-8 -*-
"""按周复盘的统计数据访问。"""


def zhou_bao_hui_zong(conn):
    """按周汇总报名与到场，看活动组织的节奏稳不稳。"""
    sql = ("SELECT strftime('%Y-W%W', b.bao_ming_shijian) AS zhou,"
           " COUNT(*) AS bao_ming_shu,"
           " SUM(CASE WHEN b.shen_he = 'tongguo' THEN 1 ELSE 0 END) AS tong_guo"
           " FROM bao_ming b"
           " GROUP BY zhou ORDER BY zhou DESC LIMIT 12")
    rows = conn.execute(sql).fetchall()
    result = []
    for r in rows:
        bao = r["bao_ming_shu"] or 0
        guo = r["tong_guo"] or 0
        result.append({
            "zhou": r["zhou"],
            "bao_ming_shu": bao,
            "tong_guo": guo,
            "tong_guo_lv": round(guo * 100.0 / bao, 1) if bao else 0.0,
        })
    return result


def zhou_qi_qian_dao(conn):
    """按周汇总签到数。"""
    sql = ("SELECT strftime('%Y-W%W', q.qian_dao_shijian) AS zhou,"
           " COUNT(*) AS qian_dao_shu"
           " FROM qian_dao q GROUP BY zhou ORDER BY zhou DESC LIMIT 12")
    return [dict(r) for r in conn.execute(sql).fetchall()]


