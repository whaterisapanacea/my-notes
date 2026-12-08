# -*- coding: utf-8 -*-
"""活动数据汇总与复盘的数据访问。"""
from app.common import now_str


def hui_zong(conn, kai_shi="", jie_shu=""):
    """总览数字：活动数、报名数、通过数、到场数、男女数、年龄分布。"""
    base = " FROM bao_ming b WHERE 1 = 1"
    params = []
    if kai_shi:
        base += " AND b.bao_ming_shijian >= ?"
        params.append(kai_shi)
    if jie_shu:
        base += " AND b.bao_ming_shijian <= ?"
        params.append(jie_shu)

    zong_bao = conn.execute(
        "SELECT COUNT(*) AS n" + base, params
    ).fetchone()["n"]

    tong_guo = conn.execute(
        "SELECT COUNT(*) AS n" + base + " AND b.shen_he = 'tongguo'", params
    ).fetchone()["n"]

    dao_chang = conn.execute(
        "SELECT COUNT(DISTINCT q.bao_ming_id) AS n FROM bao_ming b"
        " LEFT JOIN qian_dao q ON q.bao_ming_id = b.id WHERE 1 = 1"
        + (" AND b.bao_ming_shijian >= ?" if kai_shi else "")
        + (" AND b.bao_ming_shijian <= ?" if jie_shu else "")
        + " AND b.shen_he = 'tongguo'",
        params,
    ).fetchone()["n"]

    nan_nv = conn.execute(
        "SELECT b.xing_bie, COUNT(*) AS n" + base + " GROUP BY b.xing_bie",
        params,
    ).fetchall()

    nian_ling = conn.execute(
        "SELECT b.nian_ling, COUNT(*) AS n" + base + " GROUP BY b.nian_ling"
        " ORDER BY b.nian_ling",
        params,
    ).fetchall()

    return {
        "zong_bao_ming": zong_bao,
        "tong_guo": tong_guo,
        "dao_chang": dao_chang,
        "nan_nv": {r["xing_bie"]: r["n"] for r in nan_nv},
        "nian_ling": [{"nian_ling": r["nian_ling"], "ren_shu": r["n"]}
                      for r in nian_ling],
    }


def by_huo_dong(conn, kai_shi="", jie_shu=""):
    """按活动拉明细：报名数、通过数、到场数、费用、活动时间。"""
    sql = ("SELECT hd.id, hd.ming_cheng, hd.lei_xing, hd.kaishi_shijian,"
           " hd.jieshu_shijian, hd.fei_yong,"
           " SUM(CASE WHEN b.shen_he = 'tongguo' THEN 1 ELSE 0 END) AS tong_guo,"
           " COUNT(DISTINCT q.bao_ming_id) AS dao_chang"
           " FROM huo_dong hd LEFT JOIN bao_ming b ON b.huo_dong_id = hd.id"
           " LEFT JOIN qian_dao q ON q.bao_ming_id = b.id"
           " WHERE 1 = 1")
    params = []
    if kai_shi:
        sql += " AND hd.kaishi_shijian >= ?"
        params.append(kai_shi)
    if jie_shu:
        sql += " AND hd.kaishi_shijian <= ?"
        params.append(jie_shu)
    sql += " GROUP BY hd.id ORDER BY hd.id DESC"
    rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def by_yue(conn, ye=1, da_xiao=12):
    """按月汇总报名数，看报名趋势。"""
    zong = conn.execute(
        "SELECT COUNT(*) AS n FROM bao_ming"
    ).fetchone()["n"]
    sql = ("SELECT substr(b.bao_ming_shijian, 1, 7) AS yue,"
           " COUNT(*) AS bao_ming_shu,"
           " SUM(CASE WHEN b.shen_he = 'tongguo' THEN 1 ELSE 0 END) AS tong_guo"
           " FROM bao_ming b GROUP BY yue ORDER BY yue DESC LIMIT ? OFFSET ?")
    params = [da_xiao, (ye - 1) * da_xiao]
    rows = conn.execute(sql, params).fetchall()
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
    return result, zong


def pai_ming_xie_yi(conn, kai_shi="", jie_shu=""):
    """报名对象构成：专场和线下活动各占多少。"""
    sql = ("SELECT zt.ming_cheng AS ming_cheng, COUNT(*) AS shu"
           " FROM bao_ming b LEFT JOIN zhuan_chang zt ON zt.id = b.zhuan_chao_id"
           " WHERE b.zhuan_chao_id IS NOT NULL")
    params = []
    if kai_shi:
        sql += " AND b.bao_ming_shijian >= ?"
        params.append(kai_shi)
    if jie_shu:
        sql += " AND b.bao_ming_shijian <= ?"
        params.append(jie_shu)
    sql += " GROUP BY zt.ming_cheng"
    zhuan = conn.execute(sql, params).fetchall()

    sql2 = ("SELECT hd.ming_cheng AS ming_cheng, COUNT(*) AS shu"
            " FROM bao_ming b LEFT JOIN huo_dong hd ON hd.id = b.huo_dong_id"
            " WHERE b.huo_dong_id IS NOT NULL")
    if kai_shi:
        sql2 += " AND b.bao_ming_shijian >= ?"
    if jie_shu:
        sql2 += " AND b.bao_ming_shijian <= ?"
    sql2 += " GROUP BY hd.ming_cheng"
    huo = conn.execute(sql2, params).fetchall()
    return ([dict(r) for r in zhuan], [dict(r) for r in huo])


def shi_fu_hui_cha(conn):
    """复盘：每个活动的到场率排个序，方便找出办得好坏的活动。"""
    sql = ("SELECT hd.ming_cheng, hd.lei_xing,"
           " COUNT(b.id) AS bao_ming_shu,"
           " SUM(CASE WHEN b.shen_he = 'tongguo' THEN 1 ELSE 0 END) AS tong_guo,"
           " COUNT(DISTINCT q.bao_ming_id) AS dao_chang"
           " FROM huo_dong hd LEFT JOIN bao_ming b ON b.huo_dong_id = hd.id"
           " LEFT JOIN qian_dao q ON q.bao_ming_id = b.id"
           " GROUP BY hd.id ORDER BY dao_chang DESC")
    rows = conn.execute(sql).fetchall()
    result = []
    for r in rows:
        bao = r["bao_ming_shu"] or 0
        tong = r["tong_guo"] or 0
        dao = r["dao_chang"] or 0
        lv = round(dao * 100.0 / tong, 1) if tong else 0.0
        result.append({
            "ming_cheng": r["ming_cheng"],
            "lei_xing": r["lei_xing"],
            "bao_ming_shu": bao,
            "tong_guo": tong,
            "dao_chang": dao,
            "dao_chang_lv": lv,
        })
    return result
