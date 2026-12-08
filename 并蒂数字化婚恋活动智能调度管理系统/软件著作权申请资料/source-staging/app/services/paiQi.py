# -*- coding: utf-8 -*-
"""场次排期的业务校验。"""
from app import dao
from app.common import (check_shijian, check_shu_liang, fen_ye,
                        ke_lai_shu_zhi, xiao_xi)
from app.models.paiQi import PaiQiIn, ChongTuIn

LEI_XING = ("chu_shi_jian_mian", "cha_hua_hu_dong", "zi_you_jiao_liu")
ZHUANG_TAI = ("paipanZhong", "paipanWancheng", "yiJieChu")


def _jian_cha_zi(pq):
    """新增前的字段校验，编辑时复用。"""
    if not pq.zhu_ti or not pq.zhu_ti.strip():
        return "场次主题不能为空"
    if not check_shijian(pq.kaishi_shijian):
        return "场次开始时间格式不对，应为 yyyy-MM-dd HH:mm:ss"
    if not check_shijian(pq.jieshu_shijian):
        return "场次结束时间格式不对，应为 yyyy-MM-dd HH:mm:ss"
    if pq.kaishi_shijian >= pq.jieshu_shijian:
        return "结束时间要晚于开始时间"
    if pq.lei_xing not in LEI_XING:
        return "场次类型不合法"
    if not pq.chang_di or not pq.chang_di.strip():
        return "场地不能为空"
    if not check_shu_liang(pq.rong_e):
        return "容量必须是正整数"
    if pq.zhuang_tai not in ZHUANG_TAI:
        return "场次状态不合法"
    return None


def lie_biao(conn, huo_dong_id="", kai_shi="", jie_shu="", lei_xing="",
             zhuang_tai="", ye="1", da_xiao="10"):
    """排期列表查询，带分页。"""
    ye, da_xiao = fen_ye(ye, da_xiao)
    rows, zong = dao.paiQi.cha_xun_lie_biao(
        conn, huo_dong_id, kai_shi, jie_shu, lei_xing, zhuang_tai,
        ye, da_xiao)
    return xiao_xi(ok=True, data={
        "lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao,
        "mo_ye": ke_lai_shu_zhi(ye, da_xiao, zong),
    })


def xiang_qing(conn, pq_id):
    row = dao.paiQi.cha_xun_xiang_qing(conn, pq_id)
    if not row:
        return xiao_xi(ok=False, msg="场次不存在或已被删除")
    return xiao_xi(ok=True, data=row)


def chong_tu_jian_cha(conn, body: ChongTuIn):
    """新增或编辑前先问一句：这个场地这个时间段撞没撞车。"""
    if not body.chang_di or not body.chang_di.strip():
        return xiao_xi(ok=False, msg="场地不能为空")
    if not check_shijian(body.kaishi_shijian) or \
            not check_shijian(body.jieshu_shijian):
        return xiao_xi(ok=False, msg="时间格式不对，应为 yyyy-MM-dd HH:mm:ss")
    if body.kaishi_shijian >= body.jieshu_shijian:
        return xiao_xi(ok=False, msg="结束时间要晚于开始时间")
    ok, msg = dao.paiQi.jian_cha_chong_tu(
        conn, body.huo_dong_id, body.chang_di, body.kaishi_shijian,
        body.jieshu_shijian, body.pai_qi_id)
    if not ok:
        return xiao_xi(ok=False, msg=msg)
    return xiao_xi(ok=True, msg=msg)


def tian_jia(conn, pq: PaiQiIn):
    err = _jian_cha_zi(pq)
    if err:
        return xiao_xi(ok=False, msg=err)
    # 活动得先存在
    if not dao.huoDong.cha_xun_xiang_qing(conn, pq.huo_dong_id):
        return xiao_xi(ok=False, msg="所属的活动不存在")
    # 场地撞车先拦下来
    ok, msg = dao.paiQi.jian_cha_chong_tu(
        conn, pq.huo_dong_id, pq.chang_di, pq.kaishi_shijian,
        pq.jieshu_shijian)
    if not ok:
        return xiao_xi(ok=False, msg=msg)
    dao.paiQi.tian_jia(conn, pq)
    return xiao_xi(ok=True, msg="场次排好了")


def geng_gai(conn, pq_id, pq: PaiQiIn):
    row = dao.paiQi.cha_xun_xiang_qing(conn, pq_id)
    if not row:
        return xiao_xi(ok=False, msg="场次不存在或已被删除")
    err = _jian_cha_zi(pq)
    if err:
        return xiao_xi(ok=False, msg=err)
    ok, msg = dao.paiQi.jian_cha_chong_tu(
        conn, pq.huo_dong_id, pq.chang_di, pq.kaishi_shijian,
        pq.jieshu_shijian, pq_id)
    if not ok:
        return xiao_xi(ok=False, msg=msg)
    dao.paiQi.geng_gai(conn, pq_id, pq)
    return xiao_xi(ok=True, msg="场次信息已更新")


def shan_chu(conn, pq_id):
    ok, msg = dao.paiQi.shan_chu(conn, pq_id)
    if not ok:
        return xiao_xi(ok=False, msg=msg)
    return xiao_xi(ok=True, msg=msg)
