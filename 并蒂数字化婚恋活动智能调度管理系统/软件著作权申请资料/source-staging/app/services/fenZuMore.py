# -*- coding: utf-8 -*-
"""分组管理的边界处理：容量校验与组名查重。"""
from app import dao
from app.common import xiao_xi


def jian_cha_rong_e_by_fen_zu(conn, fz_id, bao_ming_ids):
    """往组里塞人前看一眼：塞完会不会超过组容量。"""
    fz = dao.fenZu.cha_xun_xiang_qing(conn, fz_id)
    if not fz:
        return xiao_xi(ok=False, msg="分组不存在或已被删除")
    nei = dao.fenZu.chao_xun_cheng_yuan(conn, fz_id)
    yi_zhang = len(nei)
    # 已经在组里的不算新增
    xin_zeng = 0
    for bm_id in bao_ming_ids:
        in_zu = False
        for c in nei:
            if c["id"] == bm_id:
                in_zu = True
                break
        if not in_zu:
            xin_zeng += 1
    if fz["rong_e"] and yi_zhang + xin_zeng > fz["rong_e"]:
        return xiao_xi(
            ok=False,
            msg="组容量 " + str(fz["rong_e"]) + "，现在 " + str(yi_zhang)
            + " 人，再加 " + str(xin_zeng) + " 人就超了",
        )
    return xiao_xi(
        ok=True,
        msg="容量够，还能进 " + str(max(fz["rong_e"] - yi_zhang - xin_zeng, 0))
        + " 人",
    )


def jian_cha_zu_ming_chongfu(conn, shu_ying_id, lei_xing, ming_cheng,
                            exclude_id=None):
    """同名下同类型分组查重，建组和改名都用得上。"""
    sql = "SELECT id FROM fen_zu WHERE shu_ying_id = ? AND ming_cheng = ?"
    params = [shu_ying_id, ming_cheng]
    if exclude_id:
        sql += " AND id != ?"
        params.append(exclude_id)
    row = conn.execute(sql, params).fetchone()
    if row:
        return False, "这个分组名称已经有了，换一个"
    return True, "组名没重"
