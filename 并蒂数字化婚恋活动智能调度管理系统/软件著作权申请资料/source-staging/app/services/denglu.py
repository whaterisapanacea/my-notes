# -*- coding: utf-8 -*-
"""登录相关的业务校验。"""
import hashlib

from app import dao
from app.common import xiao_xi


def denglu(conn, username, mi_ma):
    """账号密码对了就发 token，错了给提示。"""
    if not username or not mi_ma:
        return xiao_xi(ok=False, msg="账号和密码都要填")
    mi_ma_zi = mi_ma_bao_hu(mi_ma)
    yong_hu = dao.denglu.chao_xun_yong_hu(conn, username, mi_ma_zi)
    if not yong_hu:
        return xiao_xi(ok=False, msg="账号或密码不对，请检查后再试")
    token = dao.denglu.chuang_jian_hui_yuan(conn, yong_hu["id"])
    return xiao_xi(ok=True, msg="登录成功", data={
        "token": token,
        "xing_ming": yong_hu["xing_ming"],
    })


def tui_chu(conn, token):
    """退出登录，token 失效。"""
    dao.denglu.tiao_chu_hui_yuan(conn, token)
    return xiao_xi(ok=True, msg="已退出登录")


def xian_shi_hui_yuan(conn, token):
    """页面刷新时确认会话还有效，有效就返回管理员信息。"""
    yong_hu = dao.denglu.chao_xun_yong_hu_ci(conn, token)
    if not yong_hu:
        return None
    return yong_hu


def mi_ma_bao_hu(mi_ma):
    """密码入库前先过一遍 sha256，库里不存明文。"""
    return hashlib.sha256(mi_ma.encode("utf-8")).hexdigest()
