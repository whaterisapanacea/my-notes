# -*- coding: utf-8 -*-
"""人员分组的业务校验。"""
from app import dao
from app.common import check_shu_liang, fen_ye, ke_lai_shu_zhi, xiao_xi
from app.models.fenZu import FenZuIn, FenZuMemberIn

LEI_XING = ("an_nian_dao", "an_xing_qu")


def lie_biao(conn, ming_cheng="", shu_ying_id="", lei_xing="", ye="1",
             da_xiao="10"):
    """分组列表查询，带分页和组员数。"""
    ye, da_xiao = fen_ye(ye, da_xiao)
    rows, zong = dao.fenZu.cha_xun_lie_biao(
        conn, ming_cheng, shu_ying_id, lei_xing, ye, da_xiao)
    # 顺手把所属对象的名称带出来，列表页直接显示
    for r in rows:
        if r["shu_ying_lei_xing"] == "zhuanChang":
            r["shu_ying_ming_cheng"] = dao.zhuanChang.cha_xun_xiang_qing(
                conn, r["shu_ying_id"])["ming_cheng"]
        else:
            r["shu_ying_ming_cheng"] = dao.huoDong.cha_xun_xiang_qing(
                conn, r["shu_ying_id"])["ming_cheng"]
    return xiao_xi(ok=True, data={
        "lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao,
        "mo_ye": ke_lai_shu_zhi(ye, da_xiao, zong),
    })


def xiang_qing(conn, fz_id):
    row = dao.fenZu.cha_xun_xiang_qing(conn, fz_id)
    if not row:
        return xiao_xi(ok=False, msg="分组不存在或已被删除")
    if row["shu_ying_lei_xing"] == "zhuanChang":
        row["shu_ying_ming_cheng"] = dao.zhuanChang.cha_xun_xiang_qing(
            conn, row["shu_ying_id"])["ming_cheng"]
    else:
        row["shu_ying_ming_cheng"] = dao.huoDong.cha_xun_xiang_qing(
            conn, row["shu_ying_id"])["ming_cheng"]
    return xiao_xi(ok=True, data=row)


def tian_jia(conn, fz: FenZuIn):
    """建组：所属对象先查存在，再看类型对不对得上。"""
    if not fz.ming_cheng or not fz.ming_cheng.strip():
        return xiao_xi(ok=False, msg="分组名称不能为空")
    if fz.shu_ying_lei_xing not in ("zhuanChang", "huoDong"):
        return xiao_xi(ok=False, msg="所属对象只能选专场或线下活动")
    if fz.lei_xing not in LEI_XING:
        return xiao_xi(ok=False, msg="分组类型只能选按年龄或按兴趣")
    if fz.shu_ying_lei_xing == "zhuanChang":
        if not dao.zhuanChang.cha_xun_xiang_qing(conn, fz.shu_ying_id):
            return xiao_xi(ok=False, msg="所属的专场不存在")
    else:
        if not dao.huoDong.cha_xun_xiang_qing(conn, fz.shu_ying_id):
            return xiao_xi(ok=False, msg="所属的活动不存在")
    if not check_shu_liang(fz.rong_e):
        return xiao_xi(ok=False, msg="容量上限必须是非负整数")
    dao.fenZu.tian_jia(conn, fz)
    return xiao_xi(ok=True, msg="分组创建好了")


def geng_gai(conn, fz_id, fz: FenZuIn):
    row = dao.fenZu.cha_xun_xiang_qing(conn, fz_id)
    if not row:
        return xiao_xi(ok=False, msg="分组不存在或已被删除")
    if not fz.ming_cheng or not fz.ming_cheng.strip():
        return xiao_xi(ok=False, msg="分组名称不能为空")
    if fz.lei_xing not in LEI_XING:
        return xiao_xi(ok=False, msg="分组类型只能选按年龄或按兴趣")
    if not check_shu_liang(fz.rong_e):
        return xiao_xi(ok=False, msg="容量上限必须是非负整数")
    dao.fenZu.geng_gai(conn, fz_id, fz)
    return xiao_xi(ok=True, msg="分组信息已更新")


def shan_chu(conn, fz_id):
    ok, msg = dao.fenZu.shan_chu(conn, fz_id)
    if not ok:
        return xiao_xi(ok=False, msg=msg)
    return xiao_xi(ok=True, msg=msg)


def cheng_yuan(conn, fz_id):
    """拉组员名单。"""
    row = dao.fenZu.cha_xun_xiang_qing(conn, fz_id)
    if not row:
        return xiao_xi(ok=False, msg="分组不存在或已被删除")
    rows = dao.fenZu.chao_xun_cheng_yuan(conn, fz_id)
    return xiao_xi(ok=True, data={"fen_zu": row, "cheng_yuan": rows})


def fen_pai_cheng_yuan(conn, body: FenZuMemberIn):
    """把报名的人分进组，先确认这些人存在且报名对象对得上。"""
    row = dao.fenZu.cha_xun_xiang_qing(conn, body.id)
    if not row:
        return xiao_xi(ok=False, msg="分组不存在或已被删除")
    if not body.bao_ming_ids:
        return xiao_xi(ok=False, msg="要先选人")
    for bm_id in body.bao_ming_ids:
        bm = dao.baoMing.cha_xun_xiang_qing(conn, bm_id)
        if not bm:
            return xiao_xi(ok=False, msg="报名记录 " + str(bm_id) + " 不存在")
        # 专场组只能收专场的报名，活动组只能收活动的报名
        if row["shu_ying_lei_xing"] == "zhuanChang":
            if not bm["zhuan_chao_id"]:
                return xiao_xi(
                    ok=False,
                    msg=bm["xing_ming"] + " 报的不是专场，进不了这个组",
                )
        else:
            if not bm["huo_dong_id"]:
                return xiao_xi(
                    ok=False,
                    msg=bm["xing_ming"] + " 报的不是线下活动，进不了这个组",
                )
    dao.fenZu.tian_jia_cheng_yuan(conn, body.id, body.bao_ming_ids)
    return xiao_xi(ok=True, msg="已分入 " + str(len(body.bao_ming_ids)) + " 人")


def yi_chu_cheng_yuan(conn, fz_id, bao_ming_ids):
    """把人从组里移出去。"""
    row = dao.fenZu.cha_xun_xiang_qing(conn, fz_id)
    if not row:
        return xiao_xi(ok=False, msg="分组不存在或已被删除")
    if not bao_ming_ids:
        return xiao_xi(ok=False, msg="要先选人")
    dao.fenZu.yi_chu_cheng_yuan(conn, fz_id, bao_ming_ids)
    return xiao_xi(ok=True, msg="已移出 " + str(len(bao_ming_ids)) + " 人")
