# -*- coding: utf-8 -*-
"""扫码签到与手动签到路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/qianDao", dependencies=[Depends(yao_qiu_denglu)])


@router.post("/saomaQianDao")
async def saoma_qian_dao(request: Request, body: dict):
    """扫码签到：扫签到编号，核对后登记到场。"""
    conn = db.get_db(request)
    return services.qianDaoExtra.saoma_qiandao(
        conn, body.get("bian_hao", ""), body.get("huo_dong_id"),
        body.get("zhuan_chao_id"), body.get("pai_qi_id"))


@router.post("/shouDongQianDao")
async def shou_dong_qian_dao(request: Request, body: dict):
    """手动签到：手机号对上报名的直接补签到记录。"""
    conn = db.get_db(request)
    return services.qianDaoExtra.shou_dong_qiandao(
        conn, body.get("dian_hua", ""), body.get("huo_dong_id"),
        body.get("zhuan_chao_id"), body.get("pai_qi_id"))
