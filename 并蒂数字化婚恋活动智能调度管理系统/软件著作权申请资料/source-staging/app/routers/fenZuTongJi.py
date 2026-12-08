# -*- coding: utf-8 -*-
"""分组统计路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/fenZu", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/fenBu")
async def fen_bu(request: Request, shu_ying_id: int = None):
    """分组维度统计：各组人数与男女比例。"""
    conn = db.get_db(request)
    return services.fenZuTongJi.fen_zu_fen_bu(conn, shu_ying_id)


@router.get("/manYuan")
async def man_yuan(request: Request, shu_ying_id: int):
    """分组满员情况。"""
    conn = db.get_db(request)
    return services.fenZuTongJi.man_yuan_qing_kuang(conn, shu_ying_id)


@router.get("/chengYuanShenHe")
async def cheng_yuan_shen_he(request: Request, fz_id: int):
    """组内人员审核状态分布。"""
    conn = db.get_db(request)
    data = services.fenZuTongJi.cheng_yuan_shen_he_fen_bu(conn, fz_id)
    return xiao_xi(ok=True, data=data)
