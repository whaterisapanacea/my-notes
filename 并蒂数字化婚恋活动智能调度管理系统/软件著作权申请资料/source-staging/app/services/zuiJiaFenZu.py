# -*- coding: utf-8 -*-
"""分组复盘的业务组装。"""
from app import dao
from app.common import xiao_xi


def zui_jia_fen_zu(conn):
    rows = dao.zuiJiaFenZu.zui_jia_fen_zu(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})


def dai_gai_zheng_fen_zu(conn):
    rows = dao.zuiJiaFenZu.dai_gai_zheng_fen_zu(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})
