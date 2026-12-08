# -*- coding: utf-8 -*-
"""复盘增强路由：按场次、按分组、签到趋势、复盘总口径。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/tongJi", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/byPaiQi")
async def by_pai_qi(request: Request):
    """按场次复盘：每个场次的报名、通过、签到与到场率。"""
    conn = db.get_db(request)
    return services.tongJiExtra.by_pai_qi(conn)


@router.get("/byFenZu")
async def by_fen_zu(request: Request):
    """按分组复盘：每个组的男女构成与签到情况。"""
    conn = db.get_db(request)
    return services.tongJiExtra.by_fen_zu(conn)


@router.get("/qianDaoByYue")
async def qian_dao_by_yue(request: Request):
    """按月签到趋势。"""
    conn = db.get_db(request)
    return services.tongJiExtra.qian_dao_by_yue(conn)


@router.get("/shiFuHuiZong")
async def shi_fu_hui_zong(request: Request):
    """复盘总口径：整体、专场、活动分开到场率。"""
    conn = db.get_db(request)
    return services.tongJiExtra.shi_fu_hui_zong(conn)
