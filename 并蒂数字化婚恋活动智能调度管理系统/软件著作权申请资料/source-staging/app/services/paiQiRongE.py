# -*- coding: utf-8 -*-
"""场次容量边界：签到人数不能超过排期容量，超了提醒。"""
from app import dao
from app.common import xiao_xi


def qian_dao_cha_rong_e_jian_cha(conn, pq_id):
    """签到台上签到前先看一眼：这个场次签到的人有没有超过排下来的容量。"""
    row = dao.paiQi.cha_xun_xiang_qing(conn, pq_id)
    if not row:
        return xiao_xi(ok=False, msg="场次不存在")
    yi_qian = dao.paiQi.cha_xun_chang_ci_yi_qian_dao_shu(conn, pq_id)
    if yi_qian > row["rong_e"]:
        return xiao_xi(
            ok=False,
            msg="签到人数（" + str(yi_qian) + "）已超过场次容量（"
                + str(row["rong_e"]) + "），请先核对名单",
        )
    sheng_yu = row["rong_e"] - yi_qian
    return xiao_xi(
        ok=True,
        msg="容量还剩 " + str(sheng_yu) + " 个",
        data={"sheng_yu": sheng_yu, "yi_qian": yi_qian, "rong_e": row["rong_e"]},
    )
