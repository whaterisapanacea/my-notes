# -*- coding: utf-8 -*-
"""报名的批量操作与审核边界处理。"""
from app import dao
from app.common import xiao_xi

from app.services import baoMing as svc


def pi_liang_shen_he(conn, ids, shen_he):
    """批量审核：逐条走单条审核的规则，返回成功与失败清单。"""
    if shen_he not in ("tongguo", "jujue"):
        return xiao_xi(ok=False, msg="审核结果只能选已通过或已拒绝")
    if not ids:
        return xiao_xi(ok=False, msg="要先选报名记录")
    ok_list = []
    fail_list = []
    for bm_id in ids:
        body = type("Body", (), {"id": bm_id, "shen_he": shen_he})()
        r = svc.shen_he(conn, body)
        if r["ok"]:
            ok_list.append(bm_id)
        else:
            fail_list.append({"id": bm_id, "msg": r["msg"]})
    msg = "批量审核完成：成功 " + str(len(ok_list)) + " 条"
    if fail_list:
        msg += "，失败 " + str(len(fail_list)) + " 条"
    return xiao_xi(ok=True, msg=msg, data={
        "ok_list": ok_list, "fail_list": fail_list,
    })


def shen_he_tong_guo_shi_jian_xian(conn, bm_id):
    """审核通过时再看一眼名额：通过的人数超上限就别放行。"""
    row = dao.baoMing.cha_xun_xiang_qing(conn, bm_id)
    if not row:
        return False, "报名记录不存在"
    if row["zhuan_chao_id"]:
        sheng_yu = dao.zhuanChang.chao_xun_cheng_nuo_shu(conn, row["zhuan_chao_id"])
        if sheng_yu <= 0:
            return False, "专场报名人数已满，这条过不了"
    else:
        sheng_yu = dao.huoDong.cheng_nuo_shu(conn, row["huo_dong_id"])
        if sheng_yu <= 0:
            return False, "活动报名人数已满，这条过不了"
    return True, "名额还有"
