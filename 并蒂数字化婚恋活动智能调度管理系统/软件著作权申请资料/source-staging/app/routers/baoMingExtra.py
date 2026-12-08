# -*- coding: utf-8 -*-
"""报名批量审核路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/baoMing", dependencies=[Depends(yao_qiu_denglu)])


@router.post("/piLiangShenHe")
async def pi_liang_shen_he(request: Request, ids: list, shen_he: str):
    """批量审核报名记录。"""
    conn = db.get_db(request)
    return services.baoMingExtra.pi_liang_shen_he(conn, ids, shen_he)
