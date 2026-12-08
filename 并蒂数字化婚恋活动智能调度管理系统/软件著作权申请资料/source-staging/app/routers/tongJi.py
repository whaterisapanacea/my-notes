# -*- coding: utf-8 -*-
"""活动数据汇总与复盘路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/tongJi", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/huiZong")
async def hui_zong(request: Request, kai_shi: str = "", jie_shu: str = ""):
    """总览：报名数、审核通过数、到场数、男女比例、年龄分布。"""
    conn = db.get_db(request)
    return services.tongJi.hui_zong(conn, kai_shi, jie_shu)


@router.get("/byHuoDong")
async def by_huo_dong(request: Request, kai_shi: str = "",
                      jie_shu: str = ""):
    """按活动拉报名与到场明细。"""
    conn = db.get_db(request)
    return services.tongJi.by_huo_dong(conn, kai_shi, jie_shu)


@router.get("/fenBu")
async def fen_bu(request: Request):
    """报名对象构成：专场与线下活动各占多少。"""
    conn = db.get_db(request)
    return services.tongJi.fen_bu(conn)


@router.get("/byYue")
async def by_yue(request: Request, ye: str = "1", da_xiao: str = "12"):
    """按月报名趋势。"""
    conn = db.get_db(request)
    return services.tongJi.by_yue(conn, ye, da_xiao)


@router.get("/shiFuHuiCha")
async def shi_fu_hui_cha(request: Request):
    """复盘：各活动到场率排序。"""
    conn = db.get_db(request)
    return services.tongJi.shi_fu_hui_cha(conn)
