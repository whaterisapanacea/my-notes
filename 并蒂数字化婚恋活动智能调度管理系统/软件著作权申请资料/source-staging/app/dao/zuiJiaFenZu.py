# -*- coding: utf-8 -*-
"""分组维度复盘：哪些组男女搭配好、到场积极，哪些组要改进。"""


def zui_jia_fen_zu(conn):
    """到场积极的组排前面，男女比例接近 1:1 的组加分，复盘挑标杆。"""
    sql = ("SELECT fz.id, fz.ming_cheng,"
           " SUM(CASE WHEN b.xing_bie = 'nan' THEN 1 ELSE 0 END) AS nan_shu,"
           " SUM(CASE WHEN b.xing_bie = 'nv' THEN 1 ELSE 0 END) AS nv_shu,"
           " COUNT(DISTINCT q.bao_ming_id) AS yi_qian_dao"
           " FROM fen_zu fz"
           " LEFT JOIN bao_ming b ON b.fen_zu_id = fz.id"
           " LEFT JOIN qian_dao q ON q.bao_ming_id = b.id"
           " GROUP BY fz.id ORDER BY yi_qian_dao DESC")
    rows = conn.execute(sql).fetchall()
    result = []
    for r in rows:
        nan = r["nan_shu"] or 0
        nv = r["nv_shu"] or 0
        total = nan + nv
        # 男女比例接近一半算搭配好，签到多算积极
        nan_pct = abs(nan - nv) * 100.0 / total if total else 100.0
        score = round((r["yi_qian_dao"] or 0) * 1.0
                      - nan_pct * 0.5, 1)
        result.append({
            "id": r["id"],
            "ming_cheng": r["ming_cheng"],
            "nan_shu": nan,
            "nv_shu": nv,
            "yi_qian_dao": r["yi_qian_dao"] or 0,
            "pei_tai_fen": round(100.0 - nan_pct, 1) if total else 0.0,
            "zong_fen": score,
        })
    return result


def dai_gai_zheng_fen_zu(conn):
    """需要改进的组：没人签到或男女严重失衡的组，提醒组织者关注。"""
    rows = zui_jia_fen_zu(conn)
    bad = []
    for r in rows:
        if r["yi_qian_dao"] == 0 and (r["nan_shu"] + r["nv_shu"]) > 0:
            bad.append(r)
        elif r["pei_tai_fen"] < 40 and (r["nan_shu"] + r["nv_shu"]) >= 4:
            bad.append(r)
    return bad
