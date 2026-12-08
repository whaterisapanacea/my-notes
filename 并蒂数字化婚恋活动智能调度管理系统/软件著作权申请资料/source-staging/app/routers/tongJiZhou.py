# -*- coding: utf-8 -*-
"""按周复盘路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/tongJi", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/zhouBaoHuiZong")
async def zhou_bao_hui_zong(request: Request):
    """按周汇总报名与通过。"""
    conn = db.get_db(request)
    return services.tongJiZhou.zhou_bao_hui_zong(conn)


@router.get("/zhouQiQianDao")
async def zhou_qi_qian_dao(request: Request):
    """按周汇总签到。"""
    conn = db.get_db(request)
    return services.tongJiZhou.zhou_qi_qian_dao(conn)
