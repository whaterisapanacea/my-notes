# -*- coding: utf-8 -*-
"""本周排期的业务组装。"""
from app import dao
from app.common import xiao_xi


def ben_zhou_pai_qi(conn):
    rows = dao.paiQiZhou.ben_zhou_pai_qi(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})
