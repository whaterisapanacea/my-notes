# -*- coding: utf-8 -*-
"""专场状态流转：未开始 → 报名中 → 进行中 → 已结束。"""
from app import dao
from app.common import now_str, xiao_xi

# 状态机：当前状态能流转到哪些状态
LIU_TONG = {
    "weikaishi": ("baoming",),
    "baoming": ("jinxingzhong",),
    "jinxingzhong": ("yijieshu",),
    "yijieshu": (),
}


def gai_zhuang_tai(conn, zt_id, xin_zhuang_tai):
    """专场状态流转，带合法性校验，防止跳级。"""
    row = dao.zhuanChang.cha_xun_xiang_qing(conn, zt_id)
    if not row:
        return xiao_xi(ok=False, msg="专场不存在或已被删除")
    if xin_zhuang_tai not in LIU_TONG:
        return xiao_xi(ok=False, msg="目标状态不合法")
    ke_liu = LIU_TONG.get(row["zhuang_tai"], ())
    if xin_zhuang_tai not in ke_liu:
        return xiao_xi(
            ok=False,
            msg="专场状态只能从「" + row["zhuang_tai"] + "」按顺序流转，不能跳",
        )
    # 报名中要有报名截止时间才有意义
    if xin_zhuang_tai == "baoming" and \
            not row.get("bao_ming_jiezhi_shijian"):
        return xiao_xi(ok=False, msg="要先填报名截止时间才能开报名")
    dao.zhuanChang.geng_gai_zhuang_tai(conn, zt_id, xin_zhuang_tai)
    # 专场一结束，把下面的报名状态也收个尾
    if xin_zhuang_tai == "yijieshu":
        dao.zhuanChang.shou_shi_bao_ming(conn, zt_id)
    return xiao_xi(ok=True, msg="专场状态已更新为「" + xin_zhuang_tai + "」")


def zi_dong_kai_bao_ming(conn, zt_id):
    """到了报名截止时间就自动从报名中放开，进入报名窗口的校验。"""
    row = dao.zhuanChang.cha_xun_xiang_qing(conn, zt_id)
    if not row:
        return xiao_xi(ok=False, msg="专场不存在")
    if row["zhuang_tai"] != "baoming":
        return xiao_xi(ok=False, msg="专场当前不在报名中")
    yi_bao = dao.zhuanChang.tong_guo_bao_ming_shu(conn, zt_id)
    if yi_bao >= row["ren_shang_xian_e"]:
        return xiao_xi(
            ok=False,
            msg="报名人数已满（" + str(yi_bao) + "/" +
                str(row["ren_shang_xian_e"]) + "），别再收了",
        )
    return xiao_xi(ok=True, msg="报名窗口开放中")
