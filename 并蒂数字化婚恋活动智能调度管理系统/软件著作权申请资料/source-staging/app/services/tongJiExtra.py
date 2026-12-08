# -*- coding: utf-8 -*-
"""复盘增强的业务组装。"""
from app import dao
from app.common import xiao_xi


def by_pai_qi(conn):
    """按场次复盘。"""
    rows = dao.tongJiExtra.by_pai_qi(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})


def by_fen_zu(conn):
    """按分组复盘。"""
    rows = dao.tongJiExtra.by_fen_zu(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})


def qian_dao_by_yue(conn):
    """按月签到趋势。"""
    rows = dao.tongJiExtra.qian_dao_by_yue(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})


def shi_fu_hui_zong(conn):
    """复盘总口径。"""
    data = dao.tongJiExtra.shi_fu_hui_zong(conn)
    return xiao_xi(ok=True, data=data)
