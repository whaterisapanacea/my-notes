# -*- coding: utf-8 -*-
"""场次批量操作与状态管理。"""
from app import dao
from app.common import xiao_xi


def pi_liang_shan_chu(conn, ids):
    """批量删场次：有一条签到记录就整批拦下来，宁可错拦不可错删。"""
    if not ids:
        return xiao_xi(ok=False, msg="要先选场次")
    for pq_id in ids:
        n = dao.paiQi.cha_xun_chang_ci_qian_dao_shu(conn, pq_id)
        if n > 0:
            return xiao_xi(
                ok=False,
                msg="场次 " + str(pq_id) + " 已有签到记录，不能删",
            )
    for pq_id in ids:
        dao.paiQi.shan_chu(conn, pq_id)
    return xiao_xi(
        ok=True, msg="已删除 " + str(len(ids)) + " 个场次",
    )


def gai_zhuang_tai_batch(conn, ids, zhuang_tai):
    """批量改场次状态：整批统一改成同一个状态。"""
    if zhuang_tai not in ("paipanZhong", "paipanWancheng", "yiJieChu"):
        return xiao_xi(ok=False, msg="场次状态不合法")
    if not ids:
        return xiao_xi(ok=False, msg="要先选场次")
    for pq_id in ids:
        if not dao.paiQi.cha_xun_xiang_qing(conn, pq_id):
            return xiao_xi(ok=False, msg="场次 " + str(pq_id) + " 不存在")
    for pq_id in ids:
        conn.execute(
            "UPDATE pai_qi SET zhuang_tai = ? WHERE id = ?",
            (zhuang_tai, pq_id),
        )
    conn.commit()
    return xiao_xi(ok=True, msg="已把 " + str(len(ids)) + " 个场次改为「" + zhuang_tai + "」")
