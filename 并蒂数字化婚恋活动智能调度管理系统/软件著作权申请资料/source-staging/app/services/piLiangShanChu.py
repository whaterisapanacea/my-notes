# -*- coding: utf-8 -*-
"""专场与活动的批量删除：有报名或场次就整批拦下。"""
from app import dao
from app.common import xiao_xi


def pi_liang_shan_chu_zhuan_chang(conn, ids):
    """批量删专场，任何一个专场下有报名就整批拦下来。"""
    if not ids:
        return xiao_xi(ok=False, msg="要先选专场")
    for zt_id in ids:
        row = dao.zhuanChang.cha_xun_xiang_qing(conn, zt_id)
        if not row:
            return xiao_xi(ok=False, msg="专场 " + str(zt_id) + " 不存在")
        yi_bao = dao.zhuanChang.tong_guo_bao_ming_shu(conn, zt_id)
        if yi_bao > 0:
            return xiao_xi(
                ok=False,
                msg="专场 " + str(zt_id) + " 下有 " + str(yi_bao)
                + " 人报名，不能删",
            )
    for zt_id in ids:
        dao.zhuanChang.shan_chu(conn, zt_id)
    return xiao_xi(ok=True, msg="已删除 " + str(len(ids)) + " 个专场")


def pi_liang_shan_chu_huo_dong(conn, ids):
    """批量删活动，有报名或有场次的整批拦下。"""
    if not ids:
        return xiao_xi(ok=False, msg="要先选活动")
    for hd_id in ids:
        row = dao.huoDong.cha_xun_xiang_qing(conn, hd_id)
        if not row:
            return xiao_xi(ok=False, msg="活动 " + str(hd_id) + " 不存在")
        yi_bao = dao.huoDong.yi_bao_ming_shu(conn, hd_id)
        if yi_bao > 0:
            return xiao_xi(
                ok=False,
                msg="活动 " + str(hd_id) + " 下有 " + str(yi_bao)
                + " 人报名，不能删",
            )
        chang_ci = dao.huoDong.chao_xun_chang_ci_shu(conn, hd_id)
        if chang_ci > 0:
            return xiao_xi(
                ok=False,
                msg="活动 " + str(hd_id) + " 下有 " + str(chang_ci)
                + " 个场次，不能删",
            )
    for hd_id in ids:
        dao.huoDong.shan_chu(conn, hd_id)
    return xiao_xi(ok=True, msg="已删除 " + str(len(ids)) + " 个活动")
