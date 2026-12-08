# -*- coding: utf-8 -*-
"""签到管理的业务校验。"""
from app import dao
from app.common import check_dian_hua, check_shijian, fen_ye, xiao_xi
from app.models.qianDao import QianDaoIn

FANG_SHI = ("saoma", "shou_dong")
ZHUANG_TAI = ("yi_qiandao", "yi_quxiao")


def lie_biao(conn, ming_zi="", huo_dong_id="", zhuan_chao_id="",
             zhuang_tai="", kai_shi="", jie_shu="", ye="1", da_xiao="10"):
    """签到列表查询，带分页。"""
    ye, da_xiao = fen_ye(ye, da_xiao)
    rows, zong = dao.qianDao.cha_xun_lie_biao(
        conn, ming_zi, huo_dong_id, zhuan_chao_id, zhuang_tai,
        kai_shi, jie_shu, ye, da_xiao)
    return xiao_xi(ok=True, data={
        "lie_biao": rows, "zong": zong,
    })


def xiang_qing(conn, qd_id):
    row = dao.qianDao.cha_xun_xiang_qing(conn, qd_id)
    if not row:
        return xiao_xi(ok=False, msg="签到记录不存在或已被删除")
    return xiao_xi(ok=True, data=row)


def tian_jia(conn, qd: QianDaoIn):
    """补一条签到记录：报名记录得存在，手机号要能对上。"""
    if not qd.bao_ming_id:
        return xiao_xi(ok=False, msg="要先选报名记录")
    bm = dao.baoMing.cha_xun_xiang_qing(conn, qd.bao_ming_id)
    if not bm:
        return xiao_xi(ok=False, msg="报名记录不存在，请先在报名管理里登记")
    # 签到的人和报名的得是同一人，按手机号核对
    bm_by_dian_hua = dao.qianDao.chao_xun_bao_ming_by_dian_hua(
        conn, bm["dian_hua"])
    if not bm_by_dian_hua or bm_by_dian_hua["id"] != qd.bao_ming_id:
        return xiao_xi(ok=False, msg="签到的人和报名的人对不上，请检查手机号")
    if not check_shijian(qd.qian_dao_shijian):
        return xiao_xi(ok=False, msg="签到时间格式不对，应为 yyyy-MM-dd HH:mm:ss")
    if qd.fang_shi not in FANG_SHI:
        return xiao_xi(ok=False, msg="签到方式只能选手动或扫码")
    if qd.zhuang_tai not in ZHUANG_TAI:
        return xiao_xi(ok=False, msg="签到状态不合法")
    qd.ming_zi = bm["xing_ming"]
    dao.qianDao.tian_jia(conn, qd)
    return xiao_xi(ok=True, msg="签到登记成功")


def geng_gai(conn, qd_id, qd: QianDaoIn):
    row = dao.qianDao.cha_xun_xiang_qing(conn, qd_id)
    if not row:
        return xiao_xi(ok=False, msg="签到记录不存在或已被删除")
    if qd.fang_shi not in FANG_SHI:
        return xiao_xi(ok=False, msg="签到方式只能选手动或扫码")
    if qd.zhuang_tai not in ZHUANG_TAI:
        return xiao_xi(ok=False, msg="签到状态不合法")
    dao.qianDao.geng_gai(conn, qd_id, qd)
    return xiao_xi(ok=True, msg="签到信息已更新")


def shan_chu(conn, qd_id):
    """撤销签到。"""
    row = dao.qianDao.cha_xun_xiang_qing(conn, qd_id)
    if not row:
        return xiao_xi(ok=False, msg="签到记录不存在或已被删除")
    dao.qianDao.shan_chu(conn, qd_id)
    return xiao_xi(ok=True, msg="签到已撤销")


def dao_chang_lv(conn, huo_dong_id=None, zhuan_chao_id=None):
    """到场率统计。"""
    if huo_dong_id:
        row = dao.huoDong.cha_xun_xiang_qing(conn, huo_dong_id)
        if not row:
            return xiao_xi(ok=False, msg="活动不存在")
    if zhuan_chao_id:
        row = dao.zhuanChang.cha_xun_xiang_qing(conn, zhuan_chao_id)
        if not row:
            return xiao_xi(ok=False, msg="专场不存在")
    lv = dao.qianDao.dao_chang_lv(conn, huo_dong_id, zhuan_chao_id)
    tong_guo = 0
    if huo_dong_id:
        tong_guo = dao.huoDong.yi_bao_ming_shu(conn, huo_dong_id)
    if zhuan_chao_id:
        tong_guo = dao.zhuanChang.tong_guo_bao_ming_shu(conn, zhuan_chao_id)
    return xiao_xi(ok=True, data={
        "dao_chang_lv": lv,
        "tong_guo_shu": tong_guo,
    })
