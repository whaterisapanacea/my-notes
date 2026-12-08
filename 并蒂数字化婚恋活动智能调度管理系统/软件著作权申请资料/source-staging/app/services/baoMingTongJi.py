# -*- coding: utf-8 -*-
"""报名汇总与分布的业务组装。"""
from app import dao
from app.common import xiao_xi


def bao_ming_zong_hui(conn, kai_shi="", jie_shu=""):
    """报名汇总页：总数、审核状态、城市、职业分布。"""
    data = dao.baoMingTongJi.bao_ming_zong_hui(conn, kai_shi, jie_shu)
    return xiao_xi(ok=True, data=data)


def nian_ling_fen_bu(conn, kai_shi="", jie_shu=""):
    """年龄段分布：四档人数，复盘页男女搭配参考。"""
    dang = dao.baoMingTongJi.nian_ling_fen_bu(conn, kai_shi, jie_shu)
    zong = sum(dang.values())
    for k in list(dang.keys()):
        dang[k + "_bi"] = round(dang[k] * 100.0 / zong, 1) if zong else 0.0
    return xiao_xi(ok=True, data={"fen_bu": dang, "zong": zong})


def dong_tai_trend(conn):
    """按月报名与通过对比趋势。"""
    rows = dao.baoMingTongJi.shi_fu_hui_dong_trend(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})


def top_huo_dong(conn, dao_chang=True):
    """到场率前 5 或后 5 的活动。"""
    rows = dao.baoMingTongJi.top_huo_dong(conn, dao_chang)
    return xiao_xi(ok=True, data={"lie_biao": rows})
