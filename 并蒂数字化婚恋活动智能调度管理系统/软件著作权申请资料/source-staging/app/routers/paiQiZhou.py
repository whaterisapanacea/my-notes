# -*- coding: utf-8 -*-
"""本周排期路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/paiQi", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/benZhou")
async def ben_zhou(request: Request):
    """本周一到周日的场次总览，按天分组。"""
    conn = db.get_db(request)
    return services.paiQiZhou.ben_zhou_pai_qi(conn)
