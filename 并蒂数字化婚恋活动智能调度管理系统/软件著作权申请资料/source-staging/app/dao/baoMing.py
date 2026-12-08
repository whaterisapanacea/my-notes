# -*- coding: utf-8 -*-
"""报名管理的数据访问。"""
from app.common import now_str


def _cha_xun_sql(xing_ming="", dian_hua="", lei_xing="", shen_he="",
                 kai_shi="", jie_shu=""):
    """拼报名列表查询条件，lei_xing 传 zhuanChang 或 huoDong 来筛对象类型。"""
    sql = ("SELECT b.*, zt.ming_cheng AS zhuan_chao_ming_cheng,"
           " hd.ming_cheng AS huo_dong_ming_cheng,"
           " fz.ming_cheng AS fen_zu_ming_cheng"
           " FROM bao_ming b"
           " LEFT JOIN zhuan_chang zt ON zt.id = b.zhuan_chao_id"
           " LEFT JOIN huo_dong hd ON hd.id = b.huo_dong_id"
           " LEFT JOIN fen_zu fz ON fz.id = b.fen_zu_id WHERE 1 = 1")
    params = []
    if xing_ming:
        sql += " AND b.xing_ming LIKE ?"
        params.append("%" + xing_ming + "%")
    if dian_hua:
        sql += " AND b.dian_hua = ?"
        params.append(dian_hua)
    if lei_xing == "zhuanChang":
        sql += " AND b.zhuan_chao_id IS NOT NULL"
    elif lei_xing == "huoDong":
        sql += " AND b.huo_dong_id IS NOT NULL"
    if shen_he:
        sql += " AND b.shen_he = ?"
        params.append(shen_he)
    if kai_shi:
        sql += " AND b.bao_ming_shijian >= ?"
        params.append(kai_shi)
    if jie_shu:
        sql += " AND b.bao_ming_shijian <= ?"
        params.append(jie_shu)
    return sql, params


def cha_xun_lie_biao(conn, xing_ming="", dian_hua="", lei_xing="",
                     shen_he="", kai_shi="", jie_shu="", ye=1, da_xiao=10):
    sql, params = _cha_xun_sql(xing_ming, dian_hua, lei_xing, shen_he,
                               kai_shi, jie_shu)
    zong = conn.execute(
        "SELECT COUNT(*) AS n FROM (" + sql + ")", params
    ).fetchone()["n"]
    sql += " ORDER BY b.id DESC LIMIT ? OFFSET ?"
    params += [da_xiao, (ye - 1) * da_xiao]
    rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows], zong


def cha_xun_xiang_qing(conn, bm_id):
    row = conn.execute(
        "SELECT b.*, zt.ming_cheng AS zhuan_chao_ming_cheng,"
        " hd.ming_cheng AS huo_dong_ming_cheng,"
        " fz.ming_cheng AS fen_zu_ming_cheng"
        " FROM bao_ming b"
        " LEFT JOIN zhuan_chang zt ON zt.id = b.zhuan_chao_id"
        " LEFT JOIN huo_dong hd ON hd.id = b.huo_dong_id"
        " LEFT JOIN fen_zu fz ON fz.id = b.fen_zu_id"
        " WHERE b.id = ?",
        (bm_id,),
    ).fetchone()
    return dict(row) if row else None


def tian_jia(conn, bm):
    conn.execute(
        "INSERT INTO bao_ming"
        " (xing_ming, xing_bie, nian_ling, dian_hua, zhi_ye, cheng_shi,"
        " yao_qiu, zhuan_chao_id, huo_dong_id, pai_qi_id, bao_ming_shijian,"
        " shen_he, chuang_jian_shijian)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (bm.xing_ming, bm.xing_bie, bm.nian_ling, bm.dian_hua, bm.zhi_ye,
         bm.cheng_shi, bm.yao_qiu, bm.zhuan_chao_id, bm.huo_dong_id,
         bm.pai_qi_id, now_str(), bm.shen_he, now_str()),
    )
    conn.commit()


def geng_gai(conn, bm_id, bm):
    conn.execute(
        "UPDATE bao_ming SET xing_ming = ?, xing_bie = ?, nian_ling = ?,"
        " dian_hua = ?, zhi_ye = ?, cheng_shi = ?, yao_qiu = ?,"
        " zhuan_chao_id = ?, huo_dong_id = ?, pai_qi_id = ?, shen_he = ?,"
        " fen_zu_id = ? WHERE id = ?",
        (bm.xing_ming, bm.xing_bie, bm.nian_ling, bm.dian_hua, bm.zhi_ye,
         bm.cheng_shi, bm.yao_qiu, bm.zhuan_chao_id, bm.huo_dong_id,
         bm.pai_qi_id, bm.shen_he, bm.fen_zu_id, bm_id),
    )
    conn.commit()


def shan_chu(conn, bm_id):
    conn.execute("DELETE FROM bao_ming WHERE id = ?", (bm_id,))
    conn.commit()


def chao_xun_yi_bao_ming(conn, dian_hua, lei_xing, lei_xing_id):
    """同一个人对同一个专场或活动的重复报名，按手机号判重。"""
    if lei_xing == "zhuanChang":
        row = conn.execute(
            "SELECT id FROM bao_ming WHERE dian_hua = ? AND zhuan_chao_id = ?",
            (dian_hua, lei_xing_id),
        ).fetchone()
    else:
        row = conn.execute(
            "SELECT id FROM bao_ming WHERE dian_hua = ? AND huo_dong_id = ?",
            (dian_hua, lei_xing_id),
        ).fetchone()
    return row["id"] if row else None


def geng_gai_shen_he(conn, bm_id, shen_he):
    conn.execute(
        "UPDATE bao_ming SET shen_he = ? WHERE id = ?",
        (shen_he, bm_id),
    )
    conn.commit()


def tong_ji_shen_he(conn, kai_shi="", jie_shu=""):
    """按审核状态分组计数，总览页用。"""
    sql = ("SELECT shen_he, COUNT(*) AS n FROM bao_ming WHERE 1 = 1")
    params = []
    if kai_shi:
        sql += " AND bao_ming_shijian >= ?"
        params.append(kai_shi)
    if jie_shu:
        sql += " AND bao_ming_shijian <= ?"
        params.append(jie_shu)
    sql += " GROUP BY shen_he"
    rows = conn.execute(sql, params).fetchall()
    return {r["shen_he"]: r["n"] for r in rows}
