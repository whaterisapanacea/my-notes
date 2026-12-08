# -*- coding: utf-8 -*-
"""线上相亲专场的业务校验。"""
from app import dao
from app.common import (check_shijian, check_shu_liang, fen_ye,
                        ke_lai_shu_zhi, xiao_xi)
from app.models.zhuanChang import ZhuanChangIn

ZHUANG_TAI = ("weikaishi", "baoming", "jinxingzhong", "yijieshu")
LEI_XING_DICT = {}


def _jian_cha_zi(conn, zt):
    """新增前的字段校验，编辑时复用。"""
    if not zt.ming_cheng or not zt.ming_cheng.strip():
        return "专场名称不能为空"
    if not zt.zhu_ti or not zt.zhu_ti.strip():
        return "活动主题不能为空"
    if not check_shijian(zt.bao_ming_jiezhi_shijian):
        return "报名截止时间格式不对，应为 yyyy-MM-dd HH:mm:ss"
    if not check_shijian(zt.huo_dong_kaishi_shijian):
        return "活动开始时间格式不对，应为 yyyy-MM-dd HH:mm:ss"
    if zt.bao_ming_jiezhi_shijian >= zt.huo_dong_kaishi_shijian:
        return "报名截止时间要早于活动开始时间"
    if not check_shu_liang(zt.ren_shang_xian_e):
        return "人数上限必须是正整数"
    if zt.zhuang_tai not in ZHUANG_TAI:
        return "专场状态不合法"
    return None


def lie_biao(conn, ming_cheng="", zhuang_tai="", kai_shi="", jie_shu="",
             ye="1", da_xiao="10"):
    """列表查询，带分页和报名统计。"""
    ye, da_xiao = fen_ye(ye, da_xiao)
    rows, zong = dao.zhuanChang.cha_xun_lie_biao(
        conn, ming_cheng, zhuang_tai, kai_shi, jie_shu, ye, da_xiao)
    for r in rows:
        r["yi_bao_ming"] = dao.zhuanChang.tong_guo_bao_ming_shu(conn, r["id"])
        r["dai_shen_he"] = dao.zhuanChang.dai_shen_he_shu(conn, r["id"])
        r["sheng_yu"] = dao.zhuanChang.chao_xun_cheng_nuo_shu(conn, r["id"])
    return xiao_xi(ok=True, data={
        "lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao,
        "mo_ye": ke_lai_shu_zhi(ye, da_xiao, zong),
    })


def xiang_qing(conn, zt_id):
    row = dao.zhuanChang.cha_xun_xiang_qing(conn, zt_id)
    if not row:
        return xiao_xi(ok=False, msg="专场不存在或已被删除")
    row["yi_bao_ming"] = dao.zhuanChang.tong_guo_bao_ming_shu(conn, zt_id)
    row["dai_shen_he"] = dao.zhuanChang.dai_shen_he_shu(conn, zt_id)
    row["sheng_yu"] = dao.zhuanChang.chao_xun_cheng_nuo_shu(conn, zt_id)
    return xiao_xi(ok=True, data=row)


def tian_jia(conn, zt: ZhuanChangIn):
    err = _jian_cha_zi(conn, zt)
    if err:
        return xiao_xi(ok=False, msg=err)
    # 专场名称查重，名字一样就提示
    if dao.zhuanChang.cha_xun_lie_biao(conn, ming_cheng=zt.ming_cheng):
        rows, _ = dao.zhuanChang.cha_xun_lie_biao(conn, ming_cheng=zt.ming_cheng)
        if rows:
            return xiao_xi(ok=False, msg="这个专场名称已经有了，换一个吧")
    dao.zhuanChang.tian_jia(conn, zt)
    return xiao_xi(ok=True, msg="专场创建好了")


def geng_gai(conn, zt_id, zt: ZhuanChangIn):
    row = dao.zhuanChang.cha_xun_xiang_qing(conn, zt_id)
    if not row:
        return xiao_xi(ok=False, msg="专场不存在或已被删除")
    err = _jian_cha_zi(conn, zt)
    if err:
        return xiao_xi(ok=False, msg=err)
    dao.zhuanChang.geng_gai(conn, zt_id, zt)
    return xiao_xi(ok=True, msg="专场信息已更新")


def shan_chu(conn, zt_id):
    row = dao.zhuanChang.cha_xun_xiang_qing(conn, zt_id)
    if not row:
        return xiao_xi(ok=False, msg="专场不存在或已被删除")
    yi_bao = dao.zhuanChang.tong_guo_bao_ming_shu(conn, zt_id)
    if yi_bao > 0:
        return xiao_xi(
            ok=False,
            msg="专场下已有 " + str(yi_bao) + " 人报名，先处理报名记录",
        )
    dao.zhuanChang.shan_chu(conn, zt_id)
    return xiao_xi(ok=True, msg="专场已删除")
