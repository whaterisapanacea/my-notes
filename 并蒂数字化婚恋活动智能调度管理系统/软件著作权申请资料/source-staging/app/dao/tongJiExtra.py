# -*- coding: utf-8 -*-
"""按场次和分组的统计数据访问，复盘页用。"""


def by_pai_qi(conn):
    """每个场次的报名数、通过数、签到数，场次维度复盘。"""
    sql = ("SELECT pq.id, pq.zhu_ti, pq.kaishi_shijian, pq.lei_xing,"
           " pq.chang_di,"
           " COUNT(DISTINCT b.id) AS bao_ming_shu,"
           " SUM(CASE WHEN b.shen_he = 'tongguo' THEN 1 ELSE 0 END) AS tong_guo,"
           " COUNT(DISTINCT q.bao_ming_id) AS yi_qian_dao"
           " FROM pai_qi pq"
           " LEFT JOIN bao_ming b ON b.pai_qi_id = pq.id"
           " LEFT JOIN qian_dao q ON q.pai_qi_id = pq.id"
           " GROUP BY pq.id ORDER BY pq.kaishi_shijian")
    rows = conn.execute(sql).fetchall()
    result = []
    for r in rows:
        bao = r["bao_ming_shu"] or 0
        tong = r["tong_guo"] or 0
        qian = r["yi_qian_dao"] or 0
        result.append({
            "id": r["id"],
            "zhu_ti": r["zhu_ti"],
            "kaishi_shijian": r["kaishi_shijian"],
            "lei_xing": r["lei_xing"],
            "chang_di": r["chang_di"],
            "bao_ming_shu": bao,
            "tong_guo": tong,
            "yi_qian_dao": qian,
            "dao_chang_lv": round(qian * 100.0 / tong, 1) if tong else 0.0,
        })
    return result


def by_fen_zu(conn):
    """每个分组的男女构成和签到情况，分组维度复盘。"""
    sql = ("SELECT fz.id, fz.ming_cheng,"
           " SUM(CASE WHEN b.xing_bie = 'nan' THEN 1 ELSE 0 END) AS nan_shu,"
           " SUM(CASE WHEN b.xing_bie = 'nv' THEN 1 ELSE 0 END) AS nv_shu,"
           " COUNT(DISTINCT q.bao_ming_id) AS yi_qian_dao"
           " FROM fen_zu fz"
           " LEFT JOIN bao_ming b ON b.fen_zu_id = fz.id"
           " LEFT JOIN qian_dao q ON q.bao_ming_id = b.id"
           " GROUP BY fz.id ORDER BY fz.id DESC")
    rows = conn.execute(sql).fetchall()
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
            "nan_bi": round(nan * 100.0 / total, 1) if total else 0.0,
            "yi_qian_dao": r["yi_qian_dao"] or 0,
        })
    return result


def qian_dao_by_yue(conn):
    """按月签到数趋势，看到场组织的节奏。"""
    sql = ("SELECT substr(q.qian_dao_shijian, 1, 7) AS yue,"
           " COUNT(*) AS qian_dao_shu"
           " FROM qian_dao q GROUP BY yue ORDER BY yue DESC LIMIT 12")
    return [dict(r) for r in conn.execute(sql).fetchall()]


def shi_fu_hui_zong(conn):
    """复盘总口径：整体到场率、专场到场率、活动到场率分开算。"""
    sql = ("SELECT"
           " (SELECT COUNT(DISTINCT q.bao_ming_id) FROM bao_ming b"
           "  LEFT JOIN qian_dao q ON q.bao_ming_id = b.id"
           "  WHERE b.shen_he = 'tongguo') AS zong_dao_chang,"
           " (SELECT COUNT(*) FROM bao_ming"
           "  WHERE shen_he = 'tongguo') AS zong_tong_guo,"
           " (SELECT COUNT(DISTINCT q.bao_ming_id) FROM bao_ming b"
           "  LEFT JOIN qian_dao q ON q.bao_ming_id = b.id"
           "  WHERE b.shen_he = 'tongguo' AND b.zhuan_chao_id IS NOT NULL)"
           " AS zhuan_chao_dao,"
           " (SELECT COUNT(*) FROM bao_ming"
           "  WHERE shen_he = 'tongguo' AND zhuan_chao_id IS NOT NULL)"
           " AS zhuan_chao_tong_guo,"
           " (SELECT COUNT(DISTINCT q.bao_ming_id) FROM bao_ming b"
           "  LEFT JOIN qian_dao q ON q.bao_ming_id = b.id"
           "  WHERE b.shen_he = 'tongguo' AND b.huo_dong_id IS NOT NULL)"
           " AS huo_dong_dao,"
           " (SELECT COUNT(*) FROM bao_ming"
           "  WHERE shen_he = 'tongguo' AND huo_dong_id IS NOT NULL)"
           " AS huo_dong_tong_guo")
    row = conn.execute(sql).fetchone()
    zong_dao = row["zong_dao_chang"] or 0
    zong_guo = row["zong_tong_guo"] or 0
    zc_dao = row["zhuan_chao_dao"] or 0
    zc_guo = row["zhuan_chao_tong_guo"] or 0
    hd_dao = row["huo_dong_dao"] or 0
    hd_guo = row["huo_dong_tong_guo"] or 0
    return {
        "zong_dao_chang_lv": round(zong_dao * 100.0 / zong_guo, 1)
        if zong_guo else 0.0,
        "zhuan_chao_dao_chang_lv": round(zc_dao * 100.0 / zc_guo, 1)
        if zc_guo else 0.0,
        "huo_dong_dao_chang_lv": round(hd_dao * 100.0 / hd_guo, 1)
        if hd_guo else 0.0,
        "zong_tong_guo": zong_guo,
        "zong_dao_chang": zong_dao,
        "zhuan_chao_tong_guo": zc_guo,
        "huo_dong_tong_guo": hd_guo,
    }
