# -*- coding: utf-8 -*-
"""线上相亲专场路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu
from app.models.zhuanChang import ZhuanChangIn

router = APIRouter(prefix="/zhuanChang", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/list")
async def lie_biao(request: Request, ming_cheng: str = "", zhuang_tai: str = "",
                   kai_shi: str = "", jie_shu: str = "",
                   ye: str = "1", da_xiao: str = "10"):
    """专场列表：支持名称模糊、状态、时间区间筛选与分页。"""
    conn = db.get_db(request)
    return services.zhuanChang.lie_biao(
        conn, ming_cheng, zhuang_tai, kai_shi, jie_shu, ye, da_xiao)


@router.get("/detail")
async def xiang_qing(request: Request, zt_id: int):
    """专场详情。"""
    conn = db.get_db(request)
    return services.zhuanChang.xiang_qing(conn, zt_id)


@router.post("/add")
async def tian_jia(request: Request, zt: ZhuanChangIn):
    """创建专场。"""
    conn = db.get_db(request)
    return services.zhuanChang.tian_jia(conn, zt)


@router.post("/update")
async def geng_gai(request: Request, zt_id: int, zt: ZhuanChangIn):
    """编辑专场。"""
    conn = db.get_db(request)
    return services.zhuanChang.geng_gai(conn, zt_id, zt)


@router.post("/delete")
async def shan_chu(request: Request, zt_id: int):
    """删除专场，有报名时服务层会拦下来。"""
    conn = db.get_db(request)
    return services.zhuanChang.shan_chu(conn, zt_id)
