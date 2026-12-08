# -*- coding: utf-8 -*-
"""报名汇总与年龄段分布的统计数据访问。"""


def bao_ming_zong_hui(conn, kai_shi="", jie_shu=""):
    """报名汇总：总数、各审核状态数、各城市数、各职业 Top。"""
    base = " FROM bao_ming b WHERE 1 = 1"
    params = []
    if kai_shi:
        base += " AND b.bao_ming_shijian >= ?"
        params.append(kai_shi)
    if jie_shu:
        base += " AND b.bao_ming_shijian <= ?"
        params.append(jie_shu)

    zong = conn.execute(
        "SELECT COUNT(*) AS n" + base, params
    ).fetchone()["n"]
    dai = conn.execute(
        "SELECT COUNT(*) AS n" + base + " AND b.shen_he = 'daishenhe'", params
    ).fetchone()["n"]
    tong = conn.execute(
        "SELECT COUNT(*) AS n" + base + " AND b.shen_he = 'tongguo'", params
    ).fetchone()["n"]
    ju = conn.execute(
        "SELECT COUNT(*) AS n" + base + " AND b.shen_he = 'jujue'", params
    ).fetchone()["n"]

    cheng_shi = conn.execute(
        "SELECT b.cheng_shi, COUNT(*) AS n" + base
        + " AND b.cheng_shi != '' GROUP BY b.cheng_shi"
        " ORDER BY n DESC LIMIT 10",
        params,
    ).fetchall()
    zhi_ye = conn.execute(
        "SELECT b.zhi_ye, COUNT(*) AS n" + base
        + " AND b.zhi_ye != '' GROUP BY b.zhi_ye"
        " ORDER BY n DESC LIMIT 10",
        params,
    ).fetchall()
    return {
        "zong": zong,
        "daishenhe": dai,
        "tongguo": tong,
        "jujue": ju,
        "cheng_shi": [{"ming_cheng": r["cheng_shi"], "shu": r["n"]}
                      for r in cheng_shi],
        "zhi_ye": [{"ming_cheng": r["zhi_ye"], "shu": r["n"]}
                   for r in zhi_ye],
    }


def nian_ling_fen_bu(conn, kai_shi="", jie_shu=""):
    """年龄段分布：18-25、26-35、36-45、46 以上四档。"""
    base = " FROM bao_ming b WHERE 1 = 1"
    params = []
    if kai_shi:
        base += " AND b.bao_ming_shijian >= ?"
        params.append(kai_shi)
    if jie_shu:
        base += " AND b.bao_ming_shijian <= ?"
        params.append(jie_shu)
    rows = conn.execute(
        "SELECT b.nian_ling, COUNT(*) AS n" + base
        + " GROUP BY b.nian_ling ORDER BY b.nian_ling",
        params,
    ).fetchall()
    dang = {"18-25": 0, "26-35": 0, "36-45": 0, "46以上": 0}
    for r in rows:
        n = r["nian_ling"]
        if n <= 25:
            dang["18-25"] += r["n"]
        elif n <= 35:
            dang["26-35"] += r["n"]
        elif n <= 45:
            dang["36-45"] += r["n"]
        else:
            dang["46以上"] += r["n"]
    return dang


def shi_fu_hui_dong_trend(conn):
    """复盘动态：按月报名数与到场数对比，看活动冷热。"""
    sql = ("SELECT substr(b.bao_ming_shijian, 1, 7) AS yue,"
           " COUNT(*) AS bao_ming_shu,"
           " SUM(CASE WHEN b.shen_he = 'tongguo' THEN 1 ELSE 0 END) AS tong_guo"
           " FROM bao_ming b GROUP BY yue ORDER BY yue DESC LIMIT 12")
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
        })
    return result


def top_huo_dong(conn, dao_chang=True):
    """到场率前 5 或后 5 的活动，复盘找标杆找短板。"""
    order = "dao_chang DESC" if dao_chang else "dao_chang ASC"
    sql = ("SELECT hd.ming_cheng, hd.lei_xing,"
           " COUNT(DISTINCT q.bao_ming_id) AS dao_chang,"
           " COUNT(b.id) AS tong_guo"
           " FROM huo_dong hd"
           " LEFT JOIN bao_ming b ON b.huo_dong_id = hd.id"
           " LEFT JOIN qian_dao q ON q.bao_ming_id = b.id"
           " GROUP BY hd.id ORDER BY " + order + " LIMIT 5")
    rows = conn.execute(sql).fetchall()
    return [dict(r) for r in rows]
