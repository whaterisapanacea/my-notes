# -*- coding: utf-8 -*-
"""签到管理路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu
from app.models.qianDao import QianDaoIn

router = APIRouter(prefix="/qianDao", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/list")
async def lie_biao(request: Request, ming_zi: str = "", huo_dong_id: str = "",
                   zhuan_chao_id: str = "", zhuang_tai: str = "",
                   kai_shi: str = "", jie_shu: str = "",
                   ye: str = "1", da_xiao: str = "10"):
    """签到列表：支持姓名、报名对象、状态、时间筛选与分页。"""
    conn = db.get_db(request)
    return services.qianDao.lie_biao(
        conn, ming_zi, huo_dong_id, zhuan_chao_id, zhuang_tai,
        kai_shi, jie_shu, ye, da_xiao)


@router.get("/detail")
async def xiang_qing(request: Request, qd_id: int):
    """签到详情。"""
    conn = db.get_db(request)
    return services.qianDao.xiang_qing(conn, qd_id)


@router.post("/add")
async def tian_jia(request: Request, qd: QianDaoIn):
    """补一条签到记录。"""
    conn = db.get_db(request)
    return services.qianDao.tian_jia(conn, qd)


@router.post("/update")
async def geng_gai(request: Request, qd_id: int, qd: QianDaoIn):
    """编辑签到记录。"""
    conn = db.get_db(request)
    return services.qianDao.geng_gai(conn, qd_id, qd)


@router.post("/delete")
async def shan_chu(request: Request, qd_id: int):
    """撤销签到。"""
    conn = db.get_db(request)
    return services.qianDao.shan_chu(conn, qd_id)


@router.get("/daoChangLv")
async def dao_chang_lv(request: Request, huo_dong_id: int = None,
                       zhuan_chao_id: int = None):
    """到场率统计，可按活动或专场筛选。"""
    conn = db.get_db(request)
    return services.qianDao.dao_chang_lv(
        conn, huo_dong_id, zhuan_chao_id)
