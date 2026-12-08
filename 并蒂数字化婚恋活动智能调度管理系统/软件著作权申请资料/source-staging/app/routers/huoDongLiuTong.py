# -*- coding: utf-8 -*-
"""线下活动状态流转路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/huoDong", dependencies=[Depends(yao_qiu_denglu)])


@router.post("/changeStatus")
async def change_status(request: Request, hd_id: int, zhuang_tai: str):
    """活动状态流转：待审核 → 报名中 → 进行中 → 已结束。"""
    conn = db.get_db(request)
    return services.huoDongLiuTong.gai_zhuang_tai(conn, hd_id, zhuang_tai)


@router.get("/daiBaoMingJiHua")
async def dai_bao_ming_ji_hua(request: Request, hd_id: int):
    """报名满员进度。"""
    conn = db.get_db(request)
    return services.huoDongLiuTong.dai_bao_ming_ji_hua(conn, hd_id)
