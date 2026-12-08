# -*- coding: utf-8 -*-
"""首页增强的业务组装。"""
from app import dao
from app.common import xiao_xi


def jin_7_tian_qu_shu(conn):
    """近 7 天报名与签到趋势。"""
    rows = dao.dashboardMore.jin_7_tian_qu_shu(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})


def dai_shen_he_by_shu_ying(conn):
    """按报名对象汇总的待审核数。"""
    rows = dao.dashboardMore.dai_shen_he_by_shu_ying(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})


def shen_he_lu(conn, kai_shi="", jie_shu=""):
    """审核通过率。"""
    lv = dao.dashboardMore.shen_he_lu(conn, kai_shi, jie_shu)
    return xiao_xi(ok=True, data={"shen_he_lu": lv})
