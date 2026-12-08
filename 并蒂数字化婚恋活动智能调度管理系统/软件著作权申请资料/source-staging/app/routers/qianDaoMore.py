# -*- coding: utf-8 -*-
"""场次名单与签到台路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/qianDao", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/paiQiMingDan")
async def pai_qi_ming_dan(request: Request, pq_id: int):
    """场次人员名单：这个场次报过名的人与签到状态。"""
    conn = db.get_db(request)
    return services.qianDaoMore.pai_qi_ren_yuan_mingdan(conn, pq_id)


@router.get("/daiQianDao")
async def dai_qian_dao(request: Request, huo_dong_id: int = None,
                      zhuan_chao_id: int = None, pai_qi_id: int = None):
    """待签到名单：审核通过但还没签到的人。"""
    conn = db.get_db(request)
    return services.qianDaoMore.dai_qiandao_lie_biao(
        conn, huo_dong_id, zhuan_chao_id, pai_qi_id)


@router.get("/fenRi")
async def fen_ri(request: Request, kai_shi: str = "", jie_shu: str = ""):
    """按天签到量统计。"""
    conn = db.get_db(request)
    return services.qianDaoMore.qian_dao_fen_ri(conn, kai_shi, jie_shu)


@router.get("/nianFen")
async def nian_fen(request: Request):
    """复盘月度汇总。"""
    conn = db.get_db(request)
    return services.qianDaoMore.shi_fu_hui_nian_fen(conn)
