# -*- coding: utf-8 -*-
"""首页增强路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/dashboard", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/jin7TianQuShu")
async def jin_7_tian_qu_shu(request: Request):
    """近 7 天报名与签到趋势。"""
    conn = db.get_db(request)
    return services.dashboardMore.jin_7_tian_qu_shu(conn)


@router.get("/daiShenHeByShuYing")
async def dai_shen_he_by_shu_ying(request: Request):
    """按报名对象汇总的待审核数。"""
    conn = db.get_db(request)
    return services.dashboardMore.dai_shen_he_by_shu_ying(conn)


@router.get("/shenHeLu")
async def shen_he_lu(request: Request, kai_shi: str = "", jie_shu: str = ""):
    """审核通过率。"""
    conn = db.get_db(request)
    return services.dashboardMore.shen_he_lu(conn, kai_shi, jie_shu)
