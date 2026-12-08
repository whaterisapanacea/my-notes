# -*- coding: utf-8 -*-
"""审核工作量路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/tongJi", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/shenHeRenWu")
async def shen_he_ren_wu(request: Request, kai_shi: str = "",
                         jie_shu: str = ""):
    """按天汇总审核量与通过量。"""
    conn = db.get_db(request)
    return services.shenHeRenWu.shen_he_ren_wu(conn, kai_shi, jie_shu)
