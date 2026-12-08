# -*- coding: utf-8 -*-
"""场次排期路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu
from app.models.paiQi import PaiQiIn, ChongTuIn

router = APIRouter(prefix="/paiQi", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/list")
async def lie_biao(request: Request, huo_dong_id: str = "", kai_shi: str = "",
                   jie_shu: str = "", lei_xing: str = "",
                   zhuang_tai: str = "", ye: str = "1", da_xiao: str = "10"):
    """排期列表：支持活动、时间区间、类型、状态筛选与分页。"""
    conn = db.get_db(request)
    return services.paiQi.lie_biao(
        conn, huo_dong_id, kai_shi, jie_shu, lei_xing, zhuang_tai,
        ye, da_xiao)


@router.get("/detail")
async def xiang_qing(request: Request, pq_id: int):
    """场次详情。"""
    conn = db.get_db(request)
    return services.paiQi.xiang_qing(conn, pq_id)


@router.post("/conflictCheck")
async def chong_tu(request: Request, body: ChongTuIn):
    """新增或编辑场次前先检测场地时间段冲突。"""
    conn = db.get_db(request)
    return services.paiQi.chong_tu_jian_cha(conn, body)


@router.post("/add")
async def tian_jia(request: Request, pq: PaiQiIn):
    """创建场次排期。"""
    conn = db.get_db(request)
    return services.paiQi.tian_jia(conn, pq)


@router.post("/update")
async def geng_gai(request: Request, pq_id: int, pq: PaiQiIn):
    """编辑场次。"""
    conn = db.get_db(request)
    return services.paiQi.geng_gai(conn, pq_id, pq)


@router.post("/delete")
async def shan_chu(request: Request, pq_id: int):
    """删除场次，有签到记录时服务层会拦下来。"""
    conn = db.get_db(request)
    return services.paiQi.shan_chu(conn, pq_id)
