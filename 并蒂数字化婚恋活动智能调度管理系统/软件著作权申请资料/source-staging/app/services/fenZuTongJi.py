# -*- coding: utf-8 -*-
"""分组统计的业务组装。"""
from app import dao
from app.common import xiao_xi


def fen_zu_fen_bu(conn, shu_ying_id=None):
    """分组维度统计。"""
    rows = dao.fenZuTongJi.fen_zu_fen_bu(conn, shu_ying_id)
    return xiao_xi(ok=True, data={"lie_biao": rows})


def man_yuan_qing_kuang(conn, shu_ying_id):
    """分组满员情况。"""
    rows = dao.fenZuTongJi.man_yuan_qing_kuang(conn, shu_ying_id)
    return xiao_xi(ok=True, data={"lie_biao": rows})


def cheng_yuan_shen_he_fen_bu(conn, fz_id):
    """组内审核状态分布。"""
    data = dao.fenZuTongJi.cheng_yuan_shen_he_fen_bu(conn, fz_id)
    return xiao_xi(ok=True, data=data)
