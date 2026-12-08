# -*- coding: utf-8 -*-
"""线下活动状态流转与批量收尾处理。"""
from app import dao
from app.common import xiao_xi

LIU_TONG = {
    "daishenqing": ("baoming",),
    "baoming": ("jinxingzhong",),
    "jinxingzhong": ("yijieshu",),
    "yijieshu": (),
}


def gai_zhuang_tai(conn, hd_id, xin_zhuang_tai):
    """活动状态流转，带合法性校验。"""
    row = dao.huoDong.cha_xun_xiang_qing(conn, hd_id)
    if not row:
        return xiao_xi(ok=False, msg="活动不存在或已被删除")
    if xin_zhuang_tai not in LIU_TONG:
        return xiao_xi(ok=False, msg="目标状态不合法")
    ke_liu = LIU_TONG.get(row["zhuang_tai"], ())
    if xin_zhuang_tai not in ke_liu:
        return xiao_xi(
            ok=False,
            msg="活动状态只能从「" + row["zhuang_tai"] + "」按顺序流转，不能跳",
        )
    dao.huoDong.geng_gai_zhuang_tai(conn, hd_id, xin_zhuang_tai)
    if xin_zhuang_tai == "yijieshu":
        # 活动结束，场次一起收尾
        dao.huoDong.shou_shi_chang_ci(conn, hd_id)
    return xiao_xi(ok=True, msg="活动状态已更新为「" + xin_zhuang_tai + "」")


def dai_bao_ming_ji_hua(conn, hd_id):
    """给报名中的活动算一算：还差几个人满员。"""
    row = dao.huoDong.cha_xun_xiang_qing(conn, hd_id)
    if not row:
        return xiao_xi(ok=False, msg="活动不存在")
    yi_bao = dao.huoDong.yi_bao_ming_shu(conn, hd_id)
    sheng_yu = row["ren_shang_xian_e"] - yi_bao
    if sheng_yu <= 0:
        return xiao_xi(ok=True, msg="报名已满员", data={"sheng_yu": 0})
    return xiao_xi(
        ok=True,
        msg="还差 " + str(sheng_yu) + " 人满员",
        data={"sheng_yu": sheng_yu},
    )
