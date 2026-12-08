# -*- coding: utf-8 -*-
"""线上相亲专场的数据访问。"""
from app.common import now_str


def _cha_xun_sql(ming_cheng="", zhuang_tai="", kai_shi="", jie_shu=""):
    """拼列表查询条件，条件传空串就表示不筛这一项。"""
    sql = "SELECT * FROM zhuan_chang WHERE 1 = 1"
    params = []
    if ming_cheng:
        sql += " AND ming_cheng LIKE ?"
        params.append("%" + ming_cheng + "%")
    if zhuang_tai:
        sql += " AND zhuang_tai = ?"
        params.append(zhuang_tai)
    if kai_shi:
        sql += " AND huo_dong_kaishi_shijian >= ?"
        params.append(kai_shi)
    if jie_shu:
        sql += " AND huo_dong_kaishi_shijian <= ?"
        params.append(jie_shu)
    return sql, params


def cha_xun_lie_biao(conn, ming_cheng="", zhuang_tai="", kai_shi="", jie_shu="",
                     ye=1, da_xiao=10):
    sql, params = _cha_xun_sql(ming_cheng, zhuang_tai, kai_shi, jie_shu)
    zong = conn.execute(
        "SELECT COUNT(*) AS n FROM (" + sql + ")", params
    ).fetchone()["n"]
    sql += " ORDER BY id DESC LIMIT ? OFFSET ?"
    params += [da_xiao, (ye - 1) * da_xiao]
    rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows], zong


def cha_xun_xiang_qing(conn, zt_id):
    row = conn.execute("SELECT * FROM zhuan_chang WHERE id = ?", (zt_id,)).fetchone()
    return dict(row) if row else None


def tian_jia(conn, zt):
    conn.execute(
        "INSERT INTO zhuan_chang"
        " (ming_cheng, zhu_ti, bao_ming_jiezhi_shijian, huo_dong_kaishi_shijian,"
        " ren_shang_xian_e, jian_jie, zhuang_tai, chuang_jian_shijian)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (zt.ming_cheng, zt.zhu_ti, zt.bao_ming_jiezhi_shijian,
         zt.huo_dong_kaishi_shijian, zt.ren_shang_xian_e, zt.jian_jie,
         zt.zhuang_tai, now_str()),
    )
    conn.commit()


def geng_gai(conn, zt_id, zt):
    conn.execute(
        "UPDATE zhuan_chang SET ming_cheng = ?, zhu_ti = ?,"
        " bao_ming_jiezhi_shijian = ?, huo_dong_kaishi_shijian = ?,"
        " ren_shang_xian_e = ?, jian_jie = ?, zhuang_tai = ?"
        " WHERE id = ?",
        (zt.ming_cheng, zt.zhu_ti, zt.bao_ming_jiezhi_shijian,
         zt.huo_dong_kaishi_shijian, zt.ren_shang_xian_e, zt.jian_jie,
         zt.zhuang_tai, zt_id),
    )
    conn.commit()


def shan_chu(conn, zt_id):
    conn.execute("DELETE FROM zhuan_chang WHERE id = ?", (zt_id,))
    conn.commit()


def tong_guo_bao_ming_shu(conn, zt_id):
    """这个专场已经通过审核的报名数。"""
    row = conn.execute(
        "SELECT COUNT(*) AS n FROM bao_ming"
        " WHERE zhuan_chao_id = ? AND shen_he = 'tongguo'",
        (zt_id,),
    ).fetchone()
    return row["n"]


def dai_shen_he_shu(conn, zt_id):
    """还没审核的报名数，首页卡片用得上。"""
    row = conn.execute(
        "SELECT COUNT(*) AS n FROM bao_ming"
        " WHERE zhuan_chao_id = ? AND shen_he = 'daishenhe'",
        (zt_id,),
    ).fetchone()
    return row["n"]


def chao_xun_cheng_nuo_shu(conn, zt_id):
    """报名人数达到上限前还能再收多少人。"""
    row = conn.execute(
        "SELECT ren_shang_xian_e FROM zhuan_chang WHERE id = ?", (zt_id,)
    ).fetchone()
    if not row:
        return 0
    yi_bao = tong_guo_bao_ming_shu(conn, zt_id)
    return max(row["ren_shang_xian_e"] - yi_bao, 0)

def geng_gai_zhuang_tai(conn, zt_id, zhuang_tai):
    """专场状态流转用。"""
    conn.execute(
        "UPDATE zhuan_chang SET zhuang_tai = ? WHERE id = ?",
        (zhuang_tai, zt_id),
    )
    conn.commit()


def shou_shi_bao_ming(conn, zt_id):
    """专场结束后把还没审核的报名统一收尾，避免遗留待审核。"""
    conn.execute(
        "UPDATE bao_ming SET shen_he = 'jujue'"
        " WHERE zhuan_chao_id = ? AND shen_he = 'daishenhe'",
        (zt_id,),
    )
    conn.commit()