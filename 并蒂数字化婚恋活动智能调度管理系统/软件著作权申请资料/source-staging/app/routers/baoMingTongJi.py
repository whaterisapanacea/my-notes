# -*- coding: utf-8 -*-
"""报名汇总与分布路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/baoMing", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/zongHui")
async def zong_hui(request: Request, kai_shi: str = "", jie_shu: str = ""):
    """报名汇总：总数、审核状态、城市、职业分布。"""
    conn = db.get_db(request)
    return services.baoMingTongJi.bao_ming_zong_hui(conn, kai_shi, jie_shu)


@router.get("/nianLingFenBu")
async def nian_ling_fen_bu(request: Request, kai_shi: str = "",
                           jie_shu: str = ""):
    """年龄段分布。"""
    conn = db.get_db(request)
    return services.baoMingTongJi.nian_ling_fen_bu(conn, kai_shi, jie_shu)


@router.get("/dongTaiTrend")
async def dong_tai_trend(request: Request):
    """按月报名与通过对比趋势。"""
    conn = db.get_db(request)
    return services.baoMingTongJi.dong_tai_trend(conn)


@router.get("/topHuoDong")
async def top_huo_dong(request: Request, dao_chang: bool = True):
    """到场率前 5 或后 5 的活动。"""
    conn = db.get_db(request)
    return services.baoMingTongJi.top_huo_dong(conn, dao_chang)
