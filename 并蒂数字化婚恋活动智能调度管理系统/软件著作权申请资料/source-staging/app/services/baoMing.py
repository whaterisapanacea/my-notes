# -*- coding: utf-8 -*-
"""报名管理的业务校验。"""
from app import dao
from app.common import (check_dian_hua, check_shijian, check_shu_liang,
                        check_zheng_shu, fen_ye, ke_lai_shu_zhi, xiao_xi)
from app.models.baoMing import BaoMingIn, ShenHeIn

SHEN_HE = ("daishenhe", "tongguo", "jujue")
LEI_XING = ("zhuanChang", "huoDong")


def _ji_fei_bao_ming(conn, bm):
    """报名人数满了就别再收了。"""
    if bm.zhuan_chao_id:
        sheng_yu = dao.zhuanChang.chao_xun_cheng_nuo_shu(conn, bm.zhuan_chao_id)
        if sheng_yu <= 0:
            return "这个专场报名人数已满"
    if bm.huo_dong_id:
        sheng_yu = dao.huoDong.cheng_nuo_shu(conn, bm.huo_dong_id)
        if sheng_yu <= 0:
            return "这个活动报名人数已满"
    return None


def lie_biao(conn, xing_ming="", dian_hua="", lei_xing="", shen_he="",
             kai_shi="", jie_shu="", ye="1", da_xiao="10"):
    """报名列表查询，带分页。"""
    ye, da_xiao = fen_ye(ye, da_xiao)
    rows, zong = dao.baoMing.cha_xun_lie_biao(
        conn, xing_ming, dian_hua, lei_xing, shen_he, kai_shi, jie_shu,
        ye, da_xiao)
    return xiao_xi(ok=True, data={
        "lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao,
        "mo_ye": ke_lai_shu_zhi(ye, da_xiao, zong),
    })


def xiang_qing(conn, bm_id):
    row = dao.baoMing.cha_xun_xiang_qing(conn, bm_id)
    if not row:
        return xiao_xi(ok=False, msg="报名记录不存在或已被删除")
    return xiao_xi(ok=True, data=row)


def tian_jia(conn, bm: BaoMingIn):
    """报名登记：先查重复报名，再看名额。"""
    if not bm.xing_ming or not bm.xing_ming.strip():
        return xiao_xi(ok=False, msg="姓名不能为空")
    if bm.xing_bie not in ("nan", "nv"):
        return xiao_xi(ok=False, msg="性别只能选男或女")
    if not check_zheng_shu(bm.nian_ling):
        return xiao_xi(ok=False, msg="年龄要在 18 到 80 之间")
    if not check_dian_hua(bm.dian_hua):
        return xiao_xi(ok=False, msg="手机号必须是 11 位数字")
    if bm.zhuan_chao_id and bm.huo_dong_id:
        return xiao_xi(ok=False, msg="专场和线下活动只能选一个")
    if not bm.zhuan_chao_id and not bm.huo_dong_id:
        return xiao_xi(ok=False, msg="要选一个报名对象")

    # 同一个手机号对同一个对象重复报名就拦住
    if bm.zhuan_chao_id:
        yi_bao = dao.baoMing.chao_xun_yi_bao_ming(
            conn, bm.dian_hua, "zhuanChang", bm.zhuan_chao_id)
    else:
        yi_bao = dao.baoMing.chao_xun_yi_bao_ming(
            conn, bm.dian_hua, "huoDong", bm.huo_dong_id)
    if yi_bao:
        return xiao_xi(ok=False, msg="这个手机号已经报过名了")

    # 对象要先查存在，再看名额
    if bm.zhuan_chao_id:
        if not dao.zhuanChang.cha_xun_xiang_qing(conn, bm.zhuan_chao_id):
            return xiao_xi(ok=False, msg="报名的专场不存在")
    else:
        if not dao.huoDong.cha_xun_xiang_qing(conn, bm.huo_dong_id):
            return xiao_xi(ok=False, msg="报名的活动不存在")

    bm.zhuan_chao_id = bm.zhuan_chao_id or None
    bm.huo_dong_id = bm.huo_dong_id or None
    err = _ji_fei_bao_ming(conn, bm)
    if err:
        return xiao_xi(ok=False, msg=err)
    dao.baoMing.tian_jia(conn, bm)
    return xiao_xi(ok=True, msg="报名登记成功")


def geng_gai(conn, bm_id, bm: BaoMingIn):
    row = dao.baoMing.cha_xun_xiang_qing(conn, bm_id)
    if not row:
        return xiao_xi(ok=False, msg="报名记录不存在或已被删除")
    if not bm.xing_ming or not bm.xing_ming.strip():
        return xiao_xi(ok=False, msg="姓名不能为空")
    if bm.xing_bie not in ("nan", "nv"):
        return xiao_xi(ok=False, msg="性别只能选男或女")
    if not check_dian_hua(bm.dian_hua):
        return xiao_xi(ok=False, msg="手机号必须是 11 位数字")
    bm.zhuan_chao_id = bm.zhuan_chao_id or None
    bm.huo_dong_id = bm.huo_dong_id or None
    dao.baoMing.geng_gai(conn, bm_id, bm)
    return xiao_xi(ok=True, msg="报名信息已更新")


def shan_chu(conn, bm_id):
    row = dao.baoMing.cha_xun_xiang_qing(conn, bm_id)
    if not row:
        return xiao_xi(ok=False, msg="报名记录不存在或已被删除")
    dao.baoMing.shan_chu(conn, bm_id)
    return xiao_xi(ok=True, msg="报名记录已删除")


def shen_he(conn, body: ShenHeIn):
    """审核报名：通过或拒绝。"""
    row = dao.baoMing.cha_xun_xiang_qing(conn, body.id)
    if not row:
        return xiao_xi(ok=False, msg="报名记录不存在或已被删除")
    if body.shen_he not in SHEN_HE:
        return xiao_xi(ok=False, msg="审核结果只能选待审核、已通过、已拒绝")
    if row["shen_he"] != "daishenhe" and body.shen_he != row["shen_he"]:
        return xiao_xi(ok=False, msg="这条报名已经审核过了")
    dao.baoMing.geng_gai_shen_he(conn, body.id, body.shen_he)
    return xiao_xi(ok=True, msg="审核状态已更新")
