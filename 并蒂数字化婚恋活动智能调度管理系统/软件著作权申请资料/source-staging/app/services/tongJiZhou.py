# -*- coding: utf-8 -*-
"""按周复盘的业务组装。"""
from app import dao
from app.common import xiao_xi


def zhou_bao_hui_zong(conn):
    rows = dao.tongJiZhou.zhou_bao_hui_zong(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})


def zhou_qi_qian_dao(conn):
    rows = dao.tongJiZhou.zhou_qi_qian_dao(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})
