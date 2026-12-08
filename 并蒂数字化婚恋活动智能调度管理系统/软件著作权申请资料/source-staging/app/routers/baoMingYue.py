# -*- coding: utf-8 -*-
"""按月报名汇总路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/baoMing", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/yueBaoMingHuiZong")
async def yue_bao_ming_hui_zong(request: Request):
    """按月报名、通过、到场汇总，月报复盘用。"""
    conn = db.get_db(request)
    return services.baoMingYue.yue_bao_ming_hui_zong(conn)
