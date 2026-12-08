# -*- coding: utf-8 -*-
"""场次人员名单与时间维度签到统计的数据访问。"""


def pai_qi_ren_yuan_mingdan(conn, pq_id):
    """场次人员名单：这个场次下报过名的人，签到状态一目了然。"""
    sql = ("SELECT b.id, b.xing_ming, b.xing_bie, b.nian_ling, b.dian_hua,"
           " b.shen_he,"
           " q.id AS qd_id, q.zhuang_tai AS qd_zhuang_tai,"
           " q.fang_shi AS qd_fang_shi, q.qian_dao_shijian"
           " FROM pai_qi pq"
           " LEFT JOIN bao_ming b ON b.pai_qi_id = pq.id"
           " LEFT JOIN qian_dao q ON q.bao_ming_id = b.id"
           " WHERE pq.id = ? ORDER BY b.id")
    row = conn.execute(
        "SELECT zhu_ti, chang_di, kaishi_shijian FROM pai_qi WHERE id = ?",
        (pq_id,),
    ).fetchone()
    if not row:
        return None
    rows = conn.execute(sql, [pq_id]).fetchall()
    return {
        "pai_qi": dict(row),
        "ren_yuan": [dict(r) for r in rows],
    }


def qian_dao_fen_ri(conn, kai_shi="", jie_shu=""):
    """按天汇总签到数，签到台当日工作量用。"""
    sql = ("SELECT substr(qian_dao_shijian, 1, 10) AS ri,"
           " COUNT(*) AS qian_dao_shu"
           " FROM qian_dao WHERE 1 = 1")
    params = []
    if kai_shi:
        sql += " AND qian_dao_shijian >= ?"
        params.append(kai_shi)
    if jie_shu:
        sql += " AND qian_dao_shijian <= ?"
        params.append(jie_shu)
    sql += " GROUP BY ri ORDER BY ri DESC LIMIT 31"
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def dai_qiandao_ren_yuan(conn, huo_dong_id=None, zhuan_chao_id=None,
                         pai_qi_id=None):
    """还没签到但已通过审核的人，签到台催到场用。"""
    sql = ("SELECT b.id, b.xing_ming, b.dian_hua, b.nian_ling,"
           " q.id AS qd_id"
           " FROM bao_ming b"
           " LEFT JOIN qian_dao q ON q.bao_ming_id = b.id"
           " WHERE b.shen_he = 'tongguo' AND q.id IS NULL")
    params = []
    if huo_dong_id:
        sql += " AND b.huo_dong_id = ?"
        params.append(huo_dong_id)
    if zhuan_chao_id:
        sql += " AND b.zhuan_chao_id = ?"
        params.append(zhuan_chao_id)
    if pai_qi_id:
        sql += " AND b.pai_qi_id = ?"
        params.append(pai_qi_id)
    sql += " ORDER BY b.id LIMIT 200"
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def shi_fu_hui_nian_fen(conn):
    """复盘年度汇总：按月看报名、通过、到场三条线。"""
    sql = ("SELECT substr(b.bao_ming_shijian, 1, 7) AS yue,"
           " COUNT(*) AS bao_ming_shu,"
           " SUM(CASE WHEN b.shen_he = 'tongguo' THEN 1 ELSE 0 END) AS tong_guo,"
           " (SELECT COUNT(DISTINCT q.bao_ming_id)"
           "  FROM qian_dao q JOIN bao_ming b2 ON b2.id = q.bao_ming_id"
           "  WHERE substr(b2.bao_ming_shijian, 1, 7) ="
           "  substr(b.bao_ming_shijian, 1, 7)) AS dao_chang"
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
            "dao_chang": r["dao_chang"] or 0,
        })
    return result
