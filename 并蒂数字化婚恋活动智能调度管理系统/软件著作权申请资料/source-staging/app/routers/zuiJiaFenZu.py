# -*- coding: utf-8 -*-
"""分组复盘路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/tongJi", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/zuiJiaFenZu")
async def zui_jia_fen_zu(request: Request):
    """标杆组：签到积极、男女搭配好的组。"""
    conn = db.get_db(request)
    return services.zuiJiaFenZu.zui_jia_fen_zu(conn)


@router.get("/daiGaiZhengFenZu")
async def dai_gai_zheng_fen_zu(request: Request):
    """待改进组：没人签到或男女失衡的组。"""
    conn = db.get_db(request)
    return services.zuiJiaFenZu.dai_gai_zheng_fen_zu(conn)
