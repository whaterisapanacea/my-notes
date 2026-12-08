# -*- coding: utf-8 -*-
"""专场状态流转路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/zhuanChang", dependencies=[Depends(yao_qiu_denglu)])


@router.post("/changeStatus")
async def change_status(request: Request, zt_id: int, zhuang_tai: str):
    """专场状态流转：未开始 → 报名中 → 进行中 → 已结束。"""
    conn = db.get_db(request)
    return services.liuTong.gai_zhuang_tai(conn, zt_id, zhuang_tai)


@router.post("/openBaoMing")
async def open_bao_ming(request: Request, zt_id: int):
    """查看报名窗口状态，人满会提示。"""
    conn = db.get_db(request)
    return services.liuTong.zi_dong_kai_bao_ming(conn, zt_id)
