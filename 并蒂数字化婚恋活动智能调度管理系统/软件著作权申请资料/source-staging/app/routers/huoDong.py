# -*- coding: utf-8 -*-
"""线下相亲活动路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu
from app.models.huoDong import HuoDongIn

router = APIRouter(prefix="/huoDong", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/list")
async def lie_biao(request: Request, ming_cheng: str = "", lei_xing: str = "",
                   di_zhi: str = "", kai_shi: str = "", jie_shu: str = "",
                   zhuang_tai: str = "", ye: str = "1", da_xiao: str = "10"):
    """活动列表：支持名称、类型、地点、时间、状态筛选与分页。"""
    conn = db.get_db(request)
    return services.huoDong.lie_biao(
        conn, ming_cheng, lei_xing, di_zhi, kai_shi, jie_shu, zhuang_tai,
        ye, da_xiao)


@router.get("/detail")
async def xiang_qing(request: Request, hd_id: int):
    """活动详情。"""
    conn = db.get_db(request)
    return services.huoDong.xiang_qing(conn, hd_id)


@router.post("/add")
async def tian_jia(request: Request, hd: HuoDongIn):
    """创建线下活动。"""
    conn = db.get_db(request)
    return services.huoDong.tian_jia(conn, hd)


@router.post("/update")
async def geng_gai(request: Request, hd_id: int, hd: HuoDongIn):
    """编辑活动。"""
    conn = db.get_db(request)
    return services.huoDong.geng_gai(conn, hd_id, hd)


@router.post("/delete")
async def shan_chu(request: Request, hd_id: int):
    """删除活动，有报名或场次时服务层会拦下来。"""
    conn = db.get_db(request)
    return services.huoDong.shan_chu(conn, hd_id)
