# -*- coding: utf-8 -*-
"""线下相亲活动的数据访问。"""
from app.common import now_str


def _cha_xun_sql(ming_cheng="", lei_xing="", di_zhi="", kai_shi="",
                 jie_shu="", zhuang_tai=""):
    """拼列表查询条件，条件传空串就表示不筛这一项。"""
    sql = "SELECT * FROM huo_dong WHERE 1 = 1"
    params = []
    if ming_cheng:
        sql += " AND ming_cheng LIKE ?"
        params.append("%" + ming_cheng + "%")
    if lei_xing:
        sql += " AND lei_xing = ?"
        params.append(lei_xing)
    if di_zhi:
        sql += " AND di_zhi LIKE ?"
        params.append("%" + di_zhi + "%")
    if kai_shi:
        sql += " AND kaishi_shijian >= ?"
        params.append(kai_shi)
    if jie_shu:
        sql += " AND kaishi_shijian <= ?"
        params.append(jie_shu)
    if zhuang_tai:
        sql += " AND zhuang_tai = ?"
        params.append(zhuang_tai)
    return sql, params


def cha_xun_lie_biao(conn, ming_cheng="", lei_xing="", di_zhi="", kai_shi="",
                     jie_shu="", zhuang_tai="", ye=1, da_xiao=10):
    sql, params = _cha_xun_sql(ming_cheng, lei_xing, di_zhi, kai_shi, jie_shu,
                               zhuang_tai)
    zong = conn.execute(
        "SELECT COUNT(*) AS n FROM (" + sql + ")", params
    ).fetchone()["n"]
    sql += " ORDER BY id DESC LIMIT ? OFFSET ?"
    params += [da_xiao, (ye - 1) * da_xiao]
    rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows], zong


def cha_xun_xiang_qing(conn, hd_id):
    row = conn.execute("SELECT * FROM huo_dong WHERE id = ?", (hd_id,)).fetchone()
    return dict(row) if row else None


def tian_jia(conn, hd):
    conn.execute(
        "INSERT INTO huo_dong"
        " (ming_cheng, lei_xing, di_zhi, kaishi_shijian, jieshu_shijian,"
        " ren_shang_xian_e, fei_yong, shuo_ming, zhuang_tai, chuang_jian_shijian)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (hd.ming_cheng, hd.lei_xing, hd.di_zhi, hd.kaishi_shijian,
         hd.jieshu_shijian, hd.ren_shang_xian_e, hd.fei_yong, hd.shuo_ming,
         hd.zhuang_tai, now_str()),
    )
    conn.commit()


def geng_gai(conn, hd_id, hd):
    conn.execute(
        "UPDATE huo_dong SET ming_cheng = ?, lei_xing = ?, di_zhi = ?,"
        " kaishi_shijian = ?, jieshu_shijian = ?, ren_shang_xian_e = ?,"
        " fei_yong = ?, shuo_ming = ?, zhuang_tai = ? WHERE id = ?",
        (hd.ming_cheng, hd.lei_xing, hd.di_zhi, hd.kaishi_shijian,
         hd.jieshu_shijian, hd.ren_shang_xian_e, hd.fei_yong, hd.shuo_ming,
         hd.zhuang_tai, hd_id),
    )
    conn.commit()


def shan_chu(conn, hd_id):
    conn.execute("DELETE FROM huo_dong WHERE id = ?", (hd_id,))
    conn.commit()


def yi_bao_ming_shu(conn, hd_id):
    """这个活动已经通过审核的报名数。"""
    row = conn.execute(
        "SELECT COUNT(*) AS n FROM bao_ming"
        " WHERE huo_dong_id = ? AND shen_he = 'tongguo'",
        (hd_id,),
    ).fetchone()
    return row["n"]


def dai_shen_he_shu(conn, hd_id):
    row = conn.execute(
        "SELECT COUNT(*) AS n FROM bao_ming"
        " WHERE huo_dong_id = ? AND shen_he = 'daishenhe'",
        (hd_id,),
    ).fetchone()
    return row["n"]


def cheng_nuo_shu(conn, hd_id):
    """活动人数上限减去已报名通过的人数。"""
    row = conn.execute(
        "SELECT ren_shang_xian_e FROM huo_dong WHERE id = ?", (hd_id,)
    ).fetchone()
    if not row:
        return 0
    return max(row["ren_shang_xian_e"] - yi_bao_ming_shu(conn, hd_id), 0)


def chao_xun_chang_ci_shu(conn, hd_id):
    """活动下面排了几个场次。"""
    row = conn.execute(
        "SELECT COUNT(*) AS n FROM pai_qi WHERE huo_dong_id = ?", (hd_id,)
    ).fetchone()
    return row["n"]

def geng_gai_zhuang_tai(conn, hd_id, zhuang_tai):
    """活动状态流转用。"""
    conn.execute(
        "UPDATE huo_dong SET zhuang_tai = ? WHERE id = ?",
        (zhuang_tai, hd_id),
    )
    conn.commit()


def shou_shi_chang_ci(conn, hd_id):
    """活动结束后场次一起收尾。"""
    conn.execute(
        "UPDATE pai_qi SET zhuang_tai = 'yiJieChu' WHERE huo_dong_id = ?",
        (hd_id,),
    )
    conn.commit()