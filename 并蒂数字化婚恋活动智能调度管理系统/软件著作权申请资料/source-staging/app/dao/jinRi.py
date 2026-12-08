# -*- coding: utf-8 -*-
"""今日工作台：今天的排期、待签到场次与今日已签到流水。"""


def jin_tian_pai_qi(conn):
    """今天排期的场次，签到台开场前看一眼今天要跑哪些场次。"""
    sql = ("SELECT pq.id, pq.zhu_ti, pq.kaishi_shijian, pq.jieshu_shijian,"
           " pq.lei_xing, pq.chang_di, pq.zhu_ren, pq.zhuang_tai,"
           " hd.ming_cheng AS huo_dong_ming_cheng"
           " FROM pai_qi pq JOIN huo_dong hd ON hd.id = pq.huo_dong_id"
           " WHERE substr(pq.kaishi_shijian, 1, 10) = date('now')"
           " ORDER BY pq.kaishi_shijian")
    return [dict(r) for r in conn.execute(sql).fetchall()]


def jin_tian_dai_qian_dao(conn):
    """今天还没签到但已通过审核的人，按场次分组，签到台直接照单收人。"""
    sql = ("SELECT pq.id AS pai_qi_id, pq.zhu_ti, pq.chang_di,"
           " b.id, b.xing_ming, b.xing_bie, b.nian_ling, b.dian_hua"
           " FROM pai_qi pq"
           " JOIN bao_ming b ON b.pai_qi_id = pq.id"
           " LEFT JOIN qian_dao q ON q.bao_ming_id = b.id"
           " WHERE substr(pq.kaishi_shijian, 1, 10) = date('now')"
           " AND b.shen_he = 'tongguo' AND q.id IS NULL"
           " ORDER BY pq.kaishi_shijian, b.id")
    rows = conn.execute(sql).fetchall()
    pai_qi_map = {}
    for r in rows:
        key = r["pai_qi_id"]
        pai_qi_map.setdefault(key, {
            "pai_qi_id": key,
            "zhu_ti": r["zhu_ti"],
            "chang_di": r["chang_di"],
            "dai_qian_dao": [],
        })["dai_qian_dao"].append({
            "id": r["id"],
            "xing_ming": r["xing_ming"],
            "xing_bie": r["xing_bie"],
            "nian_ling": r["nian_ling"],
            "dian_hua": r["dian_hua"],
        })
    return list(pai_qi_map.values())


def jin_tian_yi_qian_dao_liu_shui(conn):
    """今天已签到的流水，首页时间线用。"""
    sql = ("SELECT q.id, q.ming_zi, q.qian_dao_shijian, q.fang_shi,"
           " q.bian_hao, pq.zhu_ti AS pai_qi_zhu_ti"
           " FROM qian_dao q LEFT JOIN pai_qi pq ON pq.id = q.pai_qi_id"
           " WHERE substr(q.qian_dao_shijian, 1, 10) = date('now')"
           " ORDER BY q.qian_dao_shijian DESC LIMIT 20")
    return [dict(r) for r in conn.execute(sql).fetchall()]


def jin_tian_gong_zuo_liang_biao(conn):
    """今日工作量：报名数、审结数、签到数，首页数字卡。"""
    bao = conn.execute(
        "SELECT COUNT(*) AS n FROM bao_ming"
        " WHERE substr(bao_ming_shijian, 1, 10) = date('now')"
    ).fetchone()["n"]
    shen = conn.execute(
        "SELECT COUNT(*) AS n FROM bao_ming"
        " WHERE substr(bao_ming_shijian, 1, 10) = date('now')"
        " AND shen_he != 'daishenhe'"
    ).fetchone()["n"]
    qian = conn.execute(
        "SELECT COUNT(*) AS n FROM qian_dao"
        " WHERE substr(qian_dao_shijian, 1, 10) = date('now')"
    ).fetchone()["n"]
    return {"bao_ming_shu": bao, "yi_shen_he_shu": shen,
            "qian_dao_shu": qian}
