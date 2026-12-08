# -*- coding: utf-8 -*-
"""类型分布统计的业务组装。"""
from app import dao
from app.common import xiao_xi


def huo_dong_lei_xing_fen_bu(conn):
    rows = dao.tongJiLeiXing.huo_dong_lei_xing_fen_bu(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})


def pai_qi_lei_xing_fen_bu(conn):
    rows = dao.tongJiLeiXing.pai_qi_lei_xing_fen_bu(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})
