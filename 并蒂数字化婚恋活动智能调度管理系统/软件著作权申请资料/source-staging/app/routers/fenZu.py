# -*- coding: utf-8 -*-
"""人员分组路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu
from app.models.fenZu import FenZuIn, FenZuMemberIn

router = APIRouter(prefix="/fenZu", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/list")
async def lie_biao(request: Request, ming_cheng: str = "",
                   shu_ying_id: str = "", lei_xing: str = "",
                   ye: str = "1", da_xiao: str = "10"):
    """分组列表：支持名称、所属对象、类型筛选与分页。"""
    conn = db.get_db(request)
    return services.fenZu.lie_biao(
        conn, ming_cheng, shu_ying_id, lei_xing, ye, da_xiao)


@router.get("/detail")
async def xiang_qing(request: Request, fz_id: int):
    """分组详情。"""
    conn = db.get_db(request)
    return services.fenZu.xiang_qing(conn, fz_id)


@router.get("/member")
async def cheng_yuan(request: Request, fz_id: int):
    """组员名单。"""
    conn = db.get_db(request)
    return services.fenZu.cheng_yuan(conn, fz_id)


@router.post("/add")
async def tian_jia(request: Request, fz: FenZuIn):
    """创建分组。"""
    conn = db.get_db(request)
    return services.fenZu.tian_jia(conn, fz)


@router.post("/update")
async def geng_gai(request: Request, fz_id: int, fz: FenZuIn):
    """编辑分组。"""
    conn = db.get_db(request)
    return services.fenZu.geng_gai(conn, fz_id, fz)


@router.post("/delete")
async def shan_chu(request: Request, fz_id: int):
    """删除分组，组内有成员时服务层会拦下来。"""
    conn = db.get_db(request)
    return services.fenZu.shan_chu(conn, fz_id)


@router.post("/addMember")
async def fen_pai(request: Request, body: FenZuMemberIn):
    """把报名人员分入组。"""
    conn = db.get_db(request)
    return services.fenZu.fen_pai_cheng_yuan(conn, body)


@router.post("/removeMember")
async def yi_chu(request: Request, body: dict):
    """把人员移出组。"""
    conn = db.get_db(request)
    return services.fenZu.yi_chu_cheng_yuan(
        conn, body.get("fz_id"), body.get("bao_ming_ids"))
