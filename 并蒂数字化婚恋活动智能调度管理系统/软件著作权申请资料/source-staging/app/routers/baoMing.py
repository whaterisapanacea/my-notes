# -*- coding: utf-8 -*-
"""报名管理路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu
from app.models.baoMing import BaoMingIn, ShenHeIn

router = APIRouter(prefix="/baoMing", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/list")
async def lie_biao(request: Request, xing_ming: str = "", dian_hua: str = "",
                   lei_xing: str = "", shen_he: str = "",
                   kai_shi: str = "", jie_shu: str = "",
                   ye: str = "1", da_xiao: str = "10"):
    """报名列表：支持姓名、手机号、对象类型、审核状态、时间筛选与分页。"""
    conn = db.get_db(request)
    return services.baoMing.lie_biao(
        conn, xing_ming, dian_hua, lei_xing, shen_he, kai_shi, jie_shu,
        ye, da_xiao)


@router.get("/detail")
async def xiang_qing(request: Request, bm_id: int):
    """报名详情。"""
    conn = db.get_db(request)
    return services.baoMing.xiang_qing(conn, bm_id)


@router.post("/add")
async def tian_jia(request: Request, bm: BaoMingIn):
    """报名登记。"""
    conn = db.get_db(request)
    return services.baoMing.tian_jia(conn, bm)


@router.post("/update")
async def geng_gai(request: Request, bm_id: int, bm: BaoMingIn):
    """编辑报名信息。"""
    conn = db.get_db(request)
    return services.baoMing.geng_gai(conn, bm_id, bm)


@router.post("/delete")
async def shan_chu(request: Request, bm_id: int):
    """删除报名记录。"""
    conn = db.get_db(request)
    return services.baoMing.shan_chu(conn, bm_id)


@router.post("/shenHe")
async def shen_he(request: Request, body: ShenHeIn):
    """审核报名：通过或拒绝。"""
    conn = db.get_db(request)
    return services.baoMing.shen_he(conn, body)
