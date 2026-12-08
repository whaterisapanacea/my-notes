# -*- coding: utf-8 -*-
"""会话清理路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/denglu", dependencies=[Depends(yao_qiu_denglu)])


@router.post("/qingLiShiXiaoHuiYuan")
async def qing_li_shi_xiao_hui_yuan(request: Request):
    """清理失效会话。"""
    conn = db.get_db(request)
    return services.huiYuanQingLi.qing_li_shi_xiao_hui_yuan(conn)


@router.get("/huiYuanShu")
async def hui_yuan_shu(request: Request):
    """当前在线管理员数。"""
    conn = db.get_db(request)
    return services.huiYuanQingLi.hui_yuan_shu(conn)
