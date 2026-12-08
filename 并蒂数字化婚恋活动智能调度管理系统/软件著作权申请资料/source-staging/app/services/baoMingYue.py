# -*- coding: utf-8 -*-
"""按月报名汇总的业务组装。"""
from app import dao
from app.common import xiao_xi


def yue_bao_ming_hui_zong(conn):
    rows = dao.baoMingYue.yue_bao_ming_hui_zong(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})
