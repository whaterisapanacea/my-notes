# -*- coding: utf-8 -*-
"""场次容量检查路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/paiQi", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/rongEJianCha")
async def rong_e_jian_cha(request: Request, pq_id: int):
    """签到前容量检查：签到人数超排期容量会拦下来。"""
    conn = db.get_db(request)
    return services.paiQiRongE.qian_dao_cha_rong_e_jian_cha(conn, pq_id)
