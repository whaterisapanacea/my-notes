# -*- coding: utf-8 -*-
"""首页增强：近 7 天趋势、按对象汇总的待办、审核通过率。"""
from datetime import datetime, timedelta

from app.common import now_str


def jin_7_tian_qu_shu(conn):
    """近 7 天每天报名数与签到数，首页趋势小图用。"""
    sql = ("SELECT substr(b.bao_ming_shijian, 1, 10) AS ri,"
           " COUNT(*) AS bao_ming_shu"
           " FROM bao_ming b"
           " WHERE b.bao_ming_shijian >= date('now', '-7 days')"
           " GROUP BY ri ORDER BY ri")
    bao = {r["ri"]: r["bao_ming_shu"] for r in conn.execute(sql).fetchall()}
    sql2 = ("SELECT substr(q.qian_dao_shijian, 1, 10) AS ri,"
            " COUNT(*) AS qian_dao_shu"
            " FROM qian_dao q"
            " WHERE q.qian_dao_shijian >= date('now', '-7 days')"
            " GROUP BY ri ORDER BY ri")
    qian = {r["ri"]: r["qian_dao_shu"] for r in conn.execute(sql2).fetchall()}
    # 补上没数据的日子，保持 7 天连续
    today = datetime.strptime(now_str()[:10], "%Y-%m-%d")
    rows = []
    for i in range(6, -1, -1):
        day = (today - timedelta(days=i)).strftime("%Y-%m-%d")
        rows.append({
            "ri": day,
            "bao_ming_shu": bao.get(day, 0),
            "qian_dao_shu": qian.get(day, 0),
        })
    return rows


def dai_shen_he_by_shu_ying(conn):
    """按报名对象汇总待审核数：哪个专场、哪个活动积压最多。"""
    sql = ("SELECT zt.ming_cheng AS ming_cheng, 'zhuanChang' AS lei_xing,"
           " COUNT(*) AS dai_shen_he"
           " FROM bao_ming b JOIN zhuan_chang zt ON zt.id = b.zhuan_chao_id"
           " WHERE b.shen_he = 'daishenhe' GROUP BY zt.id"
           " UNION ALL"
           " SELECT hd.ming_cheng, 'huoDong', COUNT(*)"
           " FROM bao_ming b JOIN huo_dong hd ON hd.id = b.huo_dong_id"
           " WHERE b.shen_he = 'daishenhe' GROUP BY hd.id"
           " ORDER BY dai_shen_he DESC")
    return [dict(r) for r in conn.execute(sql).fetchall()]


def shen_he_lu(conn, kai_shi="", jie_shu=""):
    """审核通过率：通过了多少 / 审了多少，抽查数据质量的口径。"""
    base = " FROM bao_ming b WHERE 1 = 1"
    params = []
    if kai_shi:
        base += " AND b.bao_ming_shijian >= ?"
        params.append(kai_shi)
    if jie_shu:
        base += " AND b.bao_ming_shijian <= ?"
        params.append(jie_shu)
    yi_shen = conn.execute(
        "SELECT COUNT(*) AS n" + base + " AND b.shen_he != 'daishenhe'", params
    ).fetchone()["n"]
    tong_guo = conn.execute(
        "SELECT COUNT(*) AS n" + base + " AND b.shen_he = 'tongguo'", params
    ).fetchone()["n"]
    if yi_shen == 0:
        return 0.0
    return round(tong_guo * 100.0 / yi_shen, 1)
