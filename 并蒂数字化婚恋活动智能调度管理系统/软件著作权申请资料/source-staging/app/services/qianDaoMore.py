# -*- coding: utf-8 -*-
"""签到台与场次名单的业务组装。"""
from app import dao
from app.common import xiao_xi



def pai_qi_ren_yuan_mingdan(conn, pq_id):
    """场次人员名单页。"""
    data = dao.qianDaoMore.pai_qi_ren_yuan_mingdan(conn, pq_id)
    if not data:
        return xiao_xi(ok=False, msg="场次不存在或已被删除")
    return xiao_xi(ok=True, data=data)


def dai_qiandao_lie_biao(conn, huo_dong_id=None, zhuan_chao_id=None,
                         pai_qi_id=None):
    """待签到名单：已通过审核但还没签到的人。"""
    rows = dao.qianDaoMore.dai_qiandao_ren_yuan(
        conn, huo_dong_id, zhuan_chao_id, pai_qi_id)
    return xiao_xi(ok=True, data={"lie_biao": rows})


def qian_dao_fen_ri(conn, kai_shi="", jie_shu=""):
    """按天签到量统计。"""
    rows = dao.qianDaoMore.qian_dao_fen_ri(conn, kai_shi, jie_shu)
    return xiao_xi(ok=True, data={"lie_biao": rows})


def shi_fu_hui_nian_fen(conn):
    """复盘月度汇总：报名、通过、通过率、到场。"""
    rows = dao.qianDaoMore.shi_fu_hui_nian_fen(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})
