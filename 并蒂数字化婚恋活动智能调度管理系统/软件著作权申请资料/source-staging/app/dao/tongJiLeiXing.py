# -*- coding: utf-8 -*-
"""活动类型与场次类型的分布统计，复盘看哪类活动受欢迎。"""


def huo_dong_lei_xing_fen_bu(conn):
    """按活动类型汇总报名数：户外拓展、桌游局各带来多少人。"""
    sql = ("SELECT hd.lei_xing,"
           " COUNT(DISTINCT hd.id) AS huo_dong_shu,"
           " COUNT(b.id) AS bao_ming_shu"
           " FROM huo_dong hd"
           " LEFT JOIN bao_ming b ON b.huo_dong_id = hd.id"
           " GROUP BY hd.lei_xing ORDER BY bao_ming_shu DESC")
    rows = conn.execute(sql).fetchall()
    return [dict(r) for r in rows]


def pai_qi_lei_xing_fen_bu(conn):
    """按场次类型汇总：初识见面、茶话互动、自由交流各排了多少场。"""
    sql = ("SELECT lei_xing, COUNT(*) AS chang_ci_shu"
           " FROM pai_qi GROUP BY lei_xing ORDER BY chang_ci_shu DESC")
    return [dict(r) for r in conn.execute(sql).fetchall()]
