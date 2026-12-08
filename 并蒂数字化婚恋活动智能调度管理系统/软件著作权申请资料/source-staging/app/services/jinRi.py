# -*- coding: utf-8 -*-
"""今日工作台的业务组装。"""
from app import dao
from app.common import xiao_xi


def jin_tian_pai_qi(conn):
    rows = dao.jinRi.jin_tian_pai_qi(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})


def jin_tian_dai_qian_dao(conn):
    rows = dao.jinRi.jin_tian_dai_qian_dao(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})


def jin_tian_yi_qian_dao_liu_shui(conn):
    rows = dao.jinRi.jin_tian_yi_qian_dao_liu_shui(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})


def jin_tian_gong_zuo_liang_biao(conn):
    data = dao.jinRi.jin_tian_gong_zuo_liang_biao(conn)
    return xiao_xi(ok=True, data=data)
