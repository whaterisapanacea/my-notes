# -*- coding: utf-8 -*-
"""公共小工具：时间、手机号、分页、返回结构、登录校验。"""
import re
import uuid
from datetime import datetime

from fastapi import Request

SHIJIAN_RE = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")
DIAN_HUA_RE = re.compile(r"^1[3-9]\d{9}$")


def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def check_shijian(s):
    """时间字符串格式必须是 yyyy-MM-dd HH:mm:ss。"""
    if not s or not SHIJIAN_RE.match(s):
        return False
    try:
        datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
        return True
    except ValueError:
        return False


def check_dian_hua(s):
    return bool(s) and bool(DIAN_HUA_RE.match(s))


def check_zheng_shu(s):
    """年龄必须是 18 到 80 之间的整数。"""
    try:
        n = int(s)
    except (TypeError, ValueError):
        return False
    return 18 <= n <= 80


def check_shu_liang(s):
    """人数上限必须是正整数。"""
    try:
        n = int(s)
    except (TypeError, ValueError):
        return False
    return n > 0


def fen_ye(ye, da_xiao):
    """分页参数：页码最小 1，每页条数 5 到 100。"""
    try:
        ye = int(ye)
    except (TypeError, ValueError):
        ye = 1
    try:
        da_xiao = int(da_xiao)
    except (TypeError, ValueError):
        da_xiao = 10
    if ye < 1:
        ye = 1
    if da_xiao < 5:
        da_xiao = 5
    if da_xiao > 100:
        da_xiao = 100
    return ye, da_xiao


def ke_lai_shu_zhi(ye, da_xiao, zong):
    """算出末页，给前端翻页用。"""
    if zong <= 0:
        return 1
    return (zong + da_xiao - 1) // da_xiao


def xiao_xi(ok=True, msg="", data=None):
    return {"ok": ok, "msg": msg, "data": data if data is not None else {}}


def shengcheng_token():
    return uuid.uuid4().hex


def chao_xun_yong_hu(request: Request):
    """从请求头里取 token，查出当前登录的管理员，查不到返回 None。"""
    token = request.headers.get("Authorization", "")
    if token.startswith("Bearer "):
        token = token[7:]
    if not token:
        return None
    from app import db as db_mod
    conn = db_mod.get_conn()
    try:
        row = conn.execute(
            "SELECT y.id, y.username, y.xing_ming FROM denglu_yong_hu y"
            " JOIN denglu_session s ON s.yong_hu_id = y.id"
            " WHERE s.token = ? AND s.shi_xiao = 1",
            (token,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def yao_qiu_denglu(request: Request):
    """登录校验依赖：没登录就抛 401，接口进不来。"""
    from fastapi import HTTPException
    yong_hu = chao_xun_yong_hu(request)
    if not yong_hu:
        raise HTTPException(status_code=401,
                            detail=xiao_xi(ok=False, msg="还没有登录，请先到登录页登录"))
    return yong_hu
