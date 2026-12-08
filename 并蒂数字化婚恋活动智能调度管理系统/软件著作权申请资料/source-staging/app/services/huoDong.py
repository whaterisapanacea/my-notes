# -*- coding: utf-8 -*-
"""线下相亲活动的业务校验。"""
from app import dao
from app.common import (check_shijian, check_shu_liang, fen_ye,
                        ke_lai_shu_zhi, xiao_xi)
from app.models.huoDong import HuoDongIn

LEI_XING = ("huwai tuozhan", "zhuoyou ju", "dushuhui", "guanyinghui",
            "chahuahui")
ZHUANG_TAI = ("daishenqing", "baoming", "jinxingzhong", "yijieshu")


def _jian_cha_zi(hd):
    """新增前的字段校验，编辑时复用。"""
    if not hd.ming_cheng or not hd.ming_cheng.strip():
        return "活动名称不能为空"
    if hd.lei_xing not in LEI_XING:
        return "活动类型不合法"
    if not hd.di_zhi or not hd.di_zhi.strip():
        return "活动地点不能为空"
    if not check_shijian(hd.kaishi_shijian):
        return "活动开始时间格式不对，应为 yyyy-MM-dd HH:mm:ss"
    if not check_shijian(hd.jieshu_shijian):
        return "活动结束时间格式不对，应为 yyyy-MM-dd HH:mm:ss"
    if hd.kaishi_shijian >= hd.jieshu_shijian:
        return "结束时间要晚于开始时间"
    if not check_shu_liang(hd.ren_shang_xian_e):
        return "人数上限必须是正整数"
    if hd.fei_yong < 0:
        return "活动费用不能是负数"
    if hd.zhuang_tai not in ZHUANG_TAI:
        return "活动状态不合法"
    return None


def lie_biao(conn, ming_cheng="", lei_xing="", di_zhi="", kai_shi="",
             jie_shu="", zhuang_tai="", ye="1", da_xiao="10"):
    """列表查询，带分页和报名统计。"""
    ye, da_xiao = fen_ye(ye, da_xiao)
    rows, zong = dao.huoDong.cha_xun_lie_biao(
        conn, ming_cheng, lei_xing, di_zhi, kai_shi, jie_shu, zhuang_tai,
        ye, da_xiao)
    for r in rows:
        r["yi_bao_ming"] = dao.huoDong.yi_bao_ming_shu(conn, r["id"])
        r["dai_shen_he"] = dao.huoDong.dai_shen_he_shu(conn, r["id"])
        r["sheng_yu"] = dao.huoDong.cheng_nuo_shu(conn, r["id"])
        r["chang_ci_shu"] = dao.huoDong.chao_xun_chang_ci_shu(conn, r["id"])
    return xiao_xi(ok=True, data={
        "lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao,
        "mo_ye": ke_lai_shu_zhi(ye, da_xiao, zong),
    })


def xiang_qing(conn, hd_id):
    row = dao.huoDong.cha_xun_xiang_qing(conn, hd_id)
    if not row:
        return xiao_xi(ok=False, msg="活动不存在或已被删除")
    row["yi_bao_ming"] = dao.huoDong.yi_bao_ming_shu(conn, hd_id)
    row["dai_shen_he"] = dao.huoDong.dai_shen_he_shu(conn, hd_id)
    row["sheng_yu"] = dao.huoDong.cheng_nuo_shu(conn, hd_id)
    row["chang_ci_shu"] = dao.huoDong.chao_xun_chang_ci_shu(conn, hd_id)
    return xiao_xi(ok=True, data=row)


def tian_jia(conn, hd: HuoDongIn):
    err = _jian_cha_zi(hd)
    if err:
        return xiao_xi(ok=False, msg=err)
    dao.huoDong.tian_jia(conn, hd)
    return xiao_xi(ok=True, msg="活动创建好了")


def geng_gai(conn, hd_id, hd: HuoDongIn):
    row = dao.huoDong.cha_xun_xiang_qing(conn, hd_id)
    if not row:
        return xiao_xi(ok=False, msg="活动不存在或已被删除")
    err = _jian_cha_zi(hd)
    if err:
        return xiao_xi(ok=False, msg=err)
    dao.huoDong.geng_gai(conn, hd_id, hd)
    return xiao_xi(ok=True, msg="活动信息已更新")


def shan_chu(conn, hd_id):
    row = dao.huoDong.cha_xun_xiang_qing(conn, hd_id)
    if not row:
        return xiao_xi(ok=False, msg="活动不存在或已被删除")
    yi_bao = dao.huoDong.yi_bao_ming_shu(conn, hd_id)
    if yi_bao > 0:
        return xiao_xi(
            ok=False,
            msg="活动下已有 " + str(yi_bao) + " 人报名，先处理报名记录",
        )
    chang_ci = dao.huoDong.chao_xun_chang_ci_shu(conn, hd_id)
    if chang_ci > 0:
        return xiao_xi(
            ok=False,
            msg="活动下已有 " + str(chang_ci) + " 个场次，先处理场次再删除",
        )
    dao.huoDong.shan_chu(conn, hd_id)
    return xiao_xi(ok=True, msg="活动已删除")
