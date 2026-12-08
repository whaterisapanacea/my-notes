# -*- coding: utf-8 -*-
"""分组边界检查路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/fenZu", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/rongEJianCha")
async def rong_e_jian_cha(request: Request, fz_id: int, bao_ming_ids: str):
    """往组里塞人前的容量检查，ids 用逗号分隔传过来。"""
    conn = db.get_db(request)
    ids = [int(i) for i in bao_ming_ids.split(",") if i.strip()]
    return services.fenZuMore.jian_cha_rong_e_by_fen_zu(conn, fz_id, ids)


@router.get("/zuMingChongFu")
async def zu_ming_chong_fu(request: Request, shu_ying_id: int,
                           ming_cheng: str, exclude_id: int = None):
    """组名查重。"""
    conn = db.get_db(request)
    ok, msg = services.fenZuMore.jian_cha_zu_ming_chongfu(
        conn, shu_ying_id, None, ming_cheng, exclude_id)
    return xiao_xi(ok=ok, msg=msg)
