# -*- coding: utf-8 -*-
"""登录路由。"""
from fastapi import APIRouter, Depends, Request

from app import db, services
from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/denglu")


@router.post("/dengLu")
async def denglu(request: Request, body: dict):
    """登录页提交的账号密码。"""
    username = body.get("username", "")
    mi_ma = body.get("mi_ma", "")
    conn = db.get_conn()
    try:
        return services.denglu.denglu(conn, username, mi_ma)
    finally:
        conn.close()


@router.post("/tuiChu")
async def tui_chu(request: Request):
    """退出登录。"""
    token = request.headers.get("Authorization", "")
    if token.startswith("Bearer "):
        token = token[7:]
    conn = db.get_conn()
    try:
        return services.denglu.tui_chu(conn, token)
    finally:
        conn.close()


@router.get("/huiYuan")
async def hui_yuan(request: Request):
    """页面刷新时确认会话有效。"""
    token = request.headers.get("Authorization", "")
    if token.startswith("Bearer "):
        token = token[7:]
    conn = db.get_conn()
    try:
        yong_hu = services.denglu.xian_shi_hui_yuan(conn, token)
        if not yong_hu:
            return xiao_xi(ok=False, msg="登录已过期，请重新登录")
        return xiao_xi(ok=True, data=yong_hu)
    finally:
        conn.close()
