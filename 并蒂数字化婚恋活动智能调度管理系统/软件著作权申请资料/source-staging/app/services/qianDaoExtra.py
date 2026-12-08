# -*- coding: utf-8 -*-
"""签到管理的扫码流程与批量操作。"""
from app.common import check_dian_hua, check_shijian, now_str, xiao_xi

from app.dao.qianDao import (chao_xun_bao_ming_by_dian_hua,
                             chao_xun_yi_qian_dao, chao_xun_bian_hao,
                             geng_gai_bian_hao_tai_tai)
from app.services import qianDao as svc

FANG_SHI = ("saoma", "shou_dong")


def saoma_qiandao(conn, bian_hao, huo_dong_id=None, zhuan_chao_id=None,
                  pai_qi_id=None):
    """扫码签到：按签到编号找记录，登记到场。

    现场扫码枪扫出编号，工作人员核对人没被重复签到后落库。
    """
    if not bian_hao or not bian_hao.strip():
        return xiao_xi(ok=False, msg="扫码内容为空，请对准二维码再试")
    row = chao_xun_bian_hao(conn, bian_hao)
    if not row:
        return xiao_xi(ok=False, msg="没扫到对应的签到记录，编号不对或已失效")
    if row["zhuang_tai"] != "yi_qiandao":
        return xiao_xi(ok=False, msg="这个编号已经签过到了，不用重复扫")
    # 编号上的场次和当前场次对不上就提醒，避免扫错活动
    if pai_qi_id and row["pai_qi_id"] and row["pai_qi_id"] != pai_qi_id:
        return xiao_xi(ok=False, msg="这个编号属于别的场次，请核对场次")
    if huo_dong_id and row["huo_dong_id"] and \
            row["huo_dong_id"] != huo_dong_id:
        return xiao_xi(ok=False, msg="这个编号属于别的活动，请核对活动")
    geng_gai_bian_hao_tai_tai(conn, row["id"])
    return xiao_xi(ok=True, msg="扫码签到成功：" + row["ming_zi"])


def shou_dong_qiandao(conn, dian_hua, huo_dong_id=None,
                      zhuan_chao_id=None, pai_qi_id=None):
    """手动签到：手机号对上报名的，直接补一条签到记录。"""
    if not check_dian_hua(dian_hua):
        return xiao_xi(ok=False, msg="手机号格式不对")
    bm = chao_xun_bao_ming_by_dian_hua(conn, dian_hua)
    if not bm:
        return xiao_xi(ok=False, msg="这个手机号没有报名记录，先去报名管理查")
    # 已经签过到的人别再补记录
    yi_qian = chao_xun_yi_qian_dao(conn, bm["id"])
    if yi_qian:
        return xiao_xi(ok=False, msg=bm["xing_ming"] + " 已经签过到了")
    # 报名的对象和当前场次对不上就提醒
    if huo_dong_id and bm["huo_dong_id"] and \
            bm["huo_dong_id"] != huo_dong_id:
        return xiao_xi(ok=False, msg="他报的不是这个活动，请核对")
    if zhuan_chao_id and bm["zhuan_chao_id"] and \
            bm["zhuan_chao_id"] != zhuan_chao_id:
        return xiao_xi(ok=False, msg="他报的不是这个专场，请核对")
    body = type("Body", (), {
        "bao_ming_id": bm["id"],
        "huo_dong_id": huo_dong_id or bm["huo_dong_id"],
        "zhuan_chao_id": zhuan_chao_id or bm["zhuan_chao_id"],
        "pai_qi_id": pai_qi_id,
        "qian_dao_shijian": now_str(),
        "fang_shi": "shou_dong",
        "zhuang_tai": "yi_qiandao",
    })()
    return svc.tian_jia(conn, body)
