# -*- coding: utf-8 -*-
"""批量删除路由：专场与活动。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/common", dependencies=[Depends(yao_qiu_denglu)])


@router.post("/piLiangDeleteZhuanChang")
async def pi_liang_delete_zhuan_chang(request: Request, ids: list):
    """批量删专场，有报名的整批拦下。"""
    conn = db.get_db(request)
    return services.piLiangShanChu.pi_liang_shan_chu_zhuan_chang(conn, ids)


@router.post("/piLiangDeleteHuoDong")
async def pi_liang_delete_huo_dong(request: Request, ids: list):
    """批量删活动，有报名或场次的整批拦下。"""
    conn = db.get_db(request)
    return services.piLiangShanChu.pi_liang_shan_chu_huo_dong(conn, ids)
