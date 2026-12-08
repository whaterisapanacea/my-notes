# -*- coding: utf-8 -*-
"""自动分组：按年龄或兴趣把报名的人分进组里。"""
from app import dao
from app.common import xiao_xi
from app.services import fenZu


def an_nian_dao_fen_zu(conn, shu_ying_id, shu_ying_lei_xing,
                       kai_shi_nian, jie_shu_nian, jian_ge):
    """按年龄段切组：18-25、26-35 这样切，人对号入座。

    先把已有的同规则分组找出来，没有就建组，再把没进组的报名往里塞。
    """
    if shu_ying_lei_xing not in ("zhuanChang", "huoDong"):
        return xiao_xi(ok=False, msg="所属对象类型不合法")
    if not isinstance(kai_shi_nian, int) or not isinstance(jie_shu_nian, int):
        return xiao_xi(ok=False, msg="年龄段必须是整数")
    if jian_ge < 1 or jian_ge > 20:
        return xiao_xi(ok=False, msg="年龄段切分间隔要在 1 到 20 之间")

    # 已有的按年龄分组先列出来，避免重复建组
    sql = ("SELECT * FROM fen_zu WHERE shu_ying_id = ? AND lei_xing = ?"
           " ORDER BY ming_cheng")
    rows = conn.execute(sql, [shu_ying_id, "an_nian_dao"]).fetchall()
    have = {r["ming_cheng"]: dict(r) for r in rows}

    # 没进组、年龄段对得上的报名记录
    if shu_ying_lei_xing == "zhuanChang":
        bm_sql = ("SELECT * FROM bao_ming WHERE zhuan_chao_id = ?"
                  " AND fen_zu_id IS NULL")
        bm_params = [shu_ying_id]
    else:
        bm_sql = ("SELECT * FROM bao_ming WHERE huo_dong_id = ?"
                  " AND fen_zu_id IS NULL")
        bm_params = [shu_ying_id]
    bm_rows = conn.execute(bm_sql, bm_params).fetchall()

    feng = {}
    for bm in bm_rows:
        d = bm["nian_ling"] - kai_shi_nian
        kuai = d // jian_ge
        ming_cheng = str(kai_shi_nian + kuai * jian_ge) + "-" + \
            str(kai_shi_nian + (kuai + 1) * jian_ge - 1) + " 岁组"
        feng.setdefault(ming_cheng, []).append(bm["id"])

    ok_list = []
    for ming_cheng, bm_ids in feng.items():
        fz = have.get(ming_cheng)
        if not fz:
            body = type("Body", (), {
                "ming_cheng": ming_cheng,
                "shu_ying_id": shu_ying_id,
                "shu_ying_lei_xing": shu_ying_lei_xing,
                "lei_xing": "an_nian_dao",
                "zu_zhang": "",
                "rong_e": len(bm_ids),
            })()
            fenZu.tian_jia(conn, body)
            fz = dao.fenZu.cha_xun_xiang_qing_by_ming_cheng(
                conn, ming_cheng, shu_ying_id)
        if not fz:
            continue
        body2 = type("Body2", (), {"id": fz["id"],
                                   "bao_ming_ids": bm_ids})()
        fenZu.fen_pai_cheng_yuan(conn, body2)
        ok_list.append(ming_cheng)

    if not ok_list:
        return xiao_xi(ok=True, msg="没有需要自动分组的人")
    return xiao_xi(
        ok=True,
        msg="已按年龄自动分成 " + str(len(ok_list)) + " 个组",
        data={"fen_zu_ming_cheng": ok_list},
    )
