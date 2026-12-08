# -*- coding: utf-8 -*-
"""类型分布统计路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/tongJi", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/huoDongLeiXing")
async def huo_dong_lei_xing(request: Request):
    """按活动类型汇总报名数。"""
    conn = db.get_db(request)
    return services.tongJiLeiXing.huo_dong_lei_xing_fen_bu(conn)


@router.get("/paiQiLeiXing")
async def pai_qi_lei_xing(request: Request):
    """按场次类型汇总场次数量。"""
    conn = db.get_db(request)
    return services.tongJiLeiXing.pai_qi_lei_xing_fen_bu(conn)
