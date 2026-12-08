# -*- coding: utf-8 -*-
"""场次批量操作路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/paiQi", dependencies=[Depends(yao_qiu_denglu)])


@router.post("/piLiangDelete")
async def pi_liang_delete(request: Request, ids: list):
    """批量删场次，有签到记录的整批拦下。"""
    conn = db.get_db(request)
    return services.paiQiMore.pi_liang_shan_chu(conn, ids)


@router.post("/changeStatus")
async def change_status(request: Request, ids: list, zhuang_tai: str):
    """批量改场次状态。"""
    conn = db.get_db(request)
    return services.paiQiMore.gai_zhuang_tai_batch(conn, ids, zhuang_tai)
