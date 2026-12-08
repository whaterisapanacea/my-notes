# -*- coding: utf-8 -*-
"""首页工作台的业务组装。"""
from app import dao
from app.common import fen_ye, xiao_xi


def gong_zuo_tai(conn):
    """首页一次拉齐：四个大数字、待审核数、最近动态、待办提醒。"""
    zong = dao.dashboard.zong_ji_shu(conn)
    dai_shen_he = dao.dashboard.dai_shen_he_shu(conn)
    lie_biao = dao.dashboard.dai_shen_he_lie_biao(conn)
    jin_ri = dao.dashboard.jin_ri_qian_dao(conn)
    huo_dong = dao.dashboard.zuijin_huo_dong(conn)
    zhuan_chang = dao.dashboard.zuijin_zhuan_chang(conn)
    dai_chu_fa = dao.dashboard.dai_chu_fa_pai_qi(conn)
    dai_qiandao = dao.dashboard.yi_paipan_dai_qiandao(conn)
    return xiao_xi(ok=True, data={
        "zong_ji_shu": zong,
        "dai_shen_he_shu": dai_shen_he,
        "dai_shen_he_lie_biao": lie_biao,
        "jin_ri_qian_dao": jin_ri,
        "zuijin_huo_dong": huo_dong,
        "zuijin_zhuan_chang": zhuan_chang,
        "dai_chu_fa_pai_qi": dai_chu_fa,
        "yi_paipan_dai_qiandao": dai_qiandao,
    })


def dai_shen_he_lie_biao(conn, ye="1", da_xiao="10"):
    """待审核报名列表页，支持翻页。"""
    ye, da_xiao = fen_ye(ye, da_xiao)
    rows = dao.dashboard.dai_shen_he_lie_biao(conn, ye, da_xiao)
    return xiao_xi(ok=True, data={
        "lie_biao": rows, "ye": ye, "da_xiao": da_xiao,
    })


def yi_pai_huo_dong_lie_biao(conn, ye="1", da_xiao="10"):
    """还没排期但已有报名的活动列表页。"""
    ye, da_xiao = fen_ye(ye, da_xiao)
    rows = dao.dashboard.dai_chu_fa_pai_qi(conn)
    return xiao_xi(ok=True, data={
        "lie_biao": rows, "ye": ye, "da_xiao": da_xiao,
    })
