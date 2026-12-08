# -*- coding: utf-8 -*-
"""今日工作台路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/dashboard", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/jinTianPaiQi")
async def jin_tian_pai_qi(request: Request):
    """今天排期的场次。"""
    conn = db.get_db(request)
    return services.jinRi.jin_tian_pai_qi(conn)


@router.get("/jinTianDaiQianDao")
async def jin_tian_dai_qian_dao(request: Request):
    """今天待签到名单，按场次分组。"""
    conn = db.get_db(request)
    return services.jinRi.jin_tian_dai_qian_dao(conn)


@router.get("/jinTianYiQianDao")
async def jin_tian_yi_qian_dao(request: Request):
    """今日已签到流水。"""
    conn = db.get_db(request)
    return services.jinRi.jin_tian_yi_qian_dao_liu_shui(conn)


@router.get("/jinTianGongZuoLiangBiao")
async def jin_tian_gong_zuo_liang_biao(request: Request):
    """今日工作量数字卡。"""
    conn = db.get_db(request)
    return services.jinRi.jin_tian_gong_zuo_liang_biao(conn)
