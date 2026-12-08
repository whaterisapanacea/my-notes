# -*- coding: utf-8 -*-
"""活动数据汇总与复盘的业务逻辑。"""
from app import dao
from app.common import fen_ye, xiao_xi


def hui_zong(conn, kai_shi="", jie_shu=""):
    """总览页：报名数、通过数、到场数、男女比例、年龄分布。"""
    data = dao.tongJi.hui_zong(conn, kai_shi, jie_shu)
    nan = data["nan_nv"].get("nan", 0)
    nv = data["nan_nv"].get("nv", 0)
    total = nan + nv
    if total:
        data["nan_bi"] = round(nan * 100.0 / total, 1)
        data["nv_bi"] = round(nv * 100.0 / total, 1)
    else:
        data["nan_bi"] = 0.0
        data["nv_bi"] = 0.0
    return xiao_xi(ok=True, data=data)


def by_huo_dong(conn, kai_shi="", jie_shu=""):
    """按活动拉明细。"""
    rows = dao.tongJi.by_huo_dong(conn, kai_shi, jie_shu)
    for r in rows:
        tong = r["tong_guo"] or 0
        bao = r["tong_guo"] and 1 or 0
        r["bao_ming_shu"] = 0
        r["dao_chang_lv"] = 0.0
    # 报名数单独查一遍，上面那个 SQL 只算了通过数
    for r in rows:
        bao_ming = dao.huoDong.yi_bao_ming_shu(conn, r["id"]) + \
            dao.huoDong.dai_shen_he_shu(conn, r["id"])
        r["bao_ming_shu"] = bao_ming
        tong = r["tong_guo"] or 0
        dao_ = r["dao_chang"] or 0
        r["dao_chang_lv"] = round(dao_ * 100.0 / tong, 1) if tong else 0.0
    return xiao_xi(ok=True, data={"lie_biao": rows})


def fen_bu(conn):
    """报名对象构成：专场和线下活动各占多少。"""
    zhuan, huo = dao.tongJi.pai_ming_xie_yi(conn)
    return xiao_xi(ok=True, data={"zhuan_chao": zhuan, "huo_dong": huo})


def by_yue(conn, ye="1", da_xiao="12"):
    """按月报名趋势。"""
    ye, da_xiao = fen_ye(ye, da_xiao)
    rows, zong = dao.tongJi.by_yue(conn, ye, da_xiao)
    return xiao_xi(ok=True, data={
        "lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao,
    })


def shi_fu_hui_cha(conn):
    """复盘明细：每个活动的到场率排序。"""
    rows = dao.tongJi.shi_fu_hui_cha(conn)
    return xiao_xi(ok=True, data={"lie_biao": rows})
