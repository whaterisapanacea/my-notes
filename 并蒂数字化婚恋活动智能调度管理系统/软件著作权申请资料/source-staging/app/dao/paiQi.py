# -*- coding: utf-8 -*-
"""场次排期的数据访问。"""
from app.common import now_str


def _cha_xun_sql(huo_dong_id="", kai_shi="", jie_shu="", lei_xing="",
                 zhuang_tai=""):
    """拼排期列表查询条件，条件传空串就表示不筛这一项。"""
    sql = "SELECT * FROM pai_qi WHERE 1 = 1"
    params = []
    if huo_dong_id:
        sql += " AND huo_dong_id = ?"
        params.append(huo_dong_id)
    if kai_shi:
        sql += " AND kaishi_shijian >= ?"
        params.append(kai_shi)
    if jie_shu:
        sql += " AND kaishi_shijian <= ?"
        params.append(jie_shu)
    if lei_xing:
        sql += " AND lei_xing = ?"
        params.append(lei_xing)
    if zhuang_tai:
        sql += " AND zhuang_tai = ?"
        params.append(zhuang_tai)
    return sql, params


def cha_xun_lie_biao(conn, huo_dong_id="", kai_shi="", jie_shu="",
                     lei_xing="", zhuang_tai="", ye=1, da_xiao=10):
    sql, params = _cha_xun_sql(huo_dong_id, kai_shi, jie_shu,
                              lei_xing, zhuang_tai)
    zong = conn.execute(
        "SELECT COUNT(*) AS n FROM (" + sql + ")", params
    ).fetchone()["n"]
    sql += " ORDER BY kaishi_shijian LIMIT ? OFFSET ?"
    params += [da_xiao, (ye - 1) * da_xiao]
    rows = conn.execute(sql, params).fetchall()
    # 顺手带上每个场次的已排人数和活动名，列表页直接用
    result = []
    for r in rows:
        row = dict(r)
        row["huo_dong_ming_cheng"] = conn.execute(
            "SELECT ming_cheng FROM huo_dong WHERE id = ?",
            (row["huo_dong_id"],),
        ).fetchone()["ming_cheng"]
        row["yi_pai_ren_shu"] = conn.execute(
            "SELECT COUNT(*) AS n FROM qian_dao WHERE pai_qi_id = ?",
            (row["id"],),
        ).fetchone()["n"]
        result.append(row)
    return result, zong


def cha_xun_xiang_qing(conn, pq_id):
    row = conn.execute("SELECT * FROM pai_qi WHERE id = ?", (pq_id,)).fetchone()
    return dict(row) if row else None


def tian_jia(conn, pq):
    conn.execute(
        "INSERT INTO pai_qi"
        " (huo_dong_id, zhu_ti, kaishi_shijian, jieshu_shijian, lei_xing,"
        " chang_di, zhu_ren, rong_e, zhuang_tai, chuang_jian_shijian)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (pq.huo_dong_id, pq.zhu_ti, pq.kaishi_shijian, pq.jieshu_shijian,
         pq.lei_xing, pq.chang_di, pq.zhu_ren, pq.rong_e, pq.zhuang_tai,
         now_str()),
    )
    conn.commit()


def geng_gai(conn, pq_id, pq):
    conn.execute(
        "UPDATE pai_qi SET zhu_ti = ?, kaishi_shijian = ?, jieshu_shijian = ?,"
        " lei_xing = ?, chang_di = ?, zhu_ren = ?, rong_e = ?, zhuang_tai = ?"
        " WHERE id = ?",
        (pq.zhu_ti, pq.kaishi_shijian, pq.jieshu_shijian, pq.lei_xing,
         pq.chang_di, pq.zhu_ren, pq.rong_e, pq.zhuang_tai, pq_id),
    )
    conn.commit()


def shan_chu(conn, pq_id):
    """删场次前先看一眼有没有签到记录，有就不让删。"""
    n = conn.execute(
        "SELECT COUNT(*) AS n FROM qian_dao WHERE pai_qi_id = ?", (pq_id,)
    ).fetchone()["n"]
    if n > 0:
        return False, "场次已经有 " + str(n) + " 条签到记录，先处理签到再删场次"
    conn.execute("DELETE FROM pai_qi WHERE id = ?", (pq_id,))
    conn.commit()
    return True, "场次排期已删除"


def jian_cha_chong_tu(conn, huo_dong_id, chang_di, kai_shi, jie_shu,
                      pai_qi_id=None):
    """同活动同场地的时间段撞车就报冲突，编辑时排除自己那条。"""
    sql = ("SELECT id, zhu_ti FROM pai_qi WHERE huo_dong_id = ?"
         " AND chang_di = ? AND kaishi_shijian < ? AND jieshu_shijian > ?")
    params = [huo_dong_id, chang_di, jie_shu, kai_shi]
    if pai_qi_id:
        sql += " AND id != ?"
        params.append(pai_qi_id)
    row = conn.execute(sql, params).fetchone()
    if row:
        return False, "这个时间段场地已被「" + row["zhu_ti"] + "」占用"
    return True, "时间段没有冲突，可以排"

def cha_xun_chang_ci_qian_dao_shu(conn, pq_id):
    """场次下有多少条签到记录，批量删场次前先问一句。"""
    row = conn.execute(
        "SELECT COUNT(*) AS n FROM qian_dao WHERE pai_qi_id = ?", (pq_id,)
    ).fetchone()
    return row["n"]

def cha_xun_chang_ci_yi_qian_dao_shu(conn, pq_id):
    """场次下已签到的记录数，容量检查用。"""
    row = conn.execute(
        "SELECT COUNT(*) AS n FROM qian_dao"
        " WHERE pai_qi_id = ? AND zhuang_tai = 'yi_qiandao'",
        (pq_id,),
    ).fetchone()
    return row["n"]