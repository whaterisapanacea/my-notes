# -*- coding: utf-8 -*-
"""首页工作台路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/dashboard", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/gongZuoTai")
async def gong_zuo_tai(request: Request):
    """首页工作台聚合数据。"""
    conn = db.get_db(request)
    return services.dashboard.gong_zuo_tai(conn)


@router.get("/daiShenHe")
async def dai_shen_he(request: Request, ye: str = "1", da_xiao: str = "10"):
    """待审核报名列表页。"""
    conn = db.get_db(request)
    return services.dashboard.dai_shen_he_lie_biao(conn, ye, da_xiao)


@router.get("/daiChuFaPaiQi")
async def dai_chu_fa_pai_qi(request: Request, ye: str = "1",
                            da_xiao: str = "10"):
    """待排期活动列表页。"""
    conn = db.get_db(request)
    return services.dashboard.yi_pai_huo_dong_lie_biao(conn, ye, da_xiao)
