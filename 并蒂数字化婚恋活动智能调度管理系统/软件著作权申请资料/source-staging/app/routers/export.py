# -*- coding: utf-8 -*-
"""导出路由：报名台账与签到台账导出 CSV。"""
from fastapi import APIRouter, Depends, Request
from fastapi.responses import PlainTextResponse

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/export", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/baoMing")
async def bao_ming(request: Request, kai_shi: str = "", jie_shu: str = ""):
    """报名台账导出。"""
    conn = db.get_db(request)
    text = services.export.bao_ming_csv(conn, kai_shi, jie_shu)
    return PlainTextResponse(
        text,
        headers={"Content-Disposition":
                 "attachment; filename=bao_ming.csv"},
    )


@router.get("/qianDao")
async def qian_dao(request: Request, kai_shi: str = "", jie_shu: str = ""):
    """签到台账导出。"""
    conn = db.get_db(request)
    text = services.export.qian_dao_csv(conn, kai_shi, jie_shu)
    return PlainTextResponse(
        text,
        headers={"Content-Disposition":
                 "attachment; filename=qian_dao.csv"},
    )
