"""会话与当前用户依赖：从 cookie 里取 token，查 sys_session 与 sys_user。"""

import time
from typing import Optional

from fastapi import Cookie, HTTPException, Request

from app.dao import session_dao, user_dao


_current_user: Optional[dict] = None


def _load_user(token: str) -> Optional[dict]:
    if not token:
        return None
    sess = session_dao.get_by_token(token)
    if not sess:
        return None
    # 过期时间兼容数字和字符串两种存法
    try:
        expire = float(sess["guoQiShiJian"])
    except (TypeError, ValueError):
        expire = 0
    if expire and time.time() > expire:
        session_dao.delete(sess["id"])
        return None
    user = user_dao.get_by_id(sess["yongHuId"])
    if not user or user["zhuangTai"] != 1:
        return None
    return user


def get_current_user(request: Request) -> dict:
    """页面与接口共用：没登录直接跳登录页，接口返回 401。"""
    token = request.cookies.get("sid")
    user = _load_user(token) if token else None
    if not user:
        raise HTTPException(status_code=401, detail="还没有登录，请先登录")
    return user


def get_current_user_optional(request: Request) -> Optional[dict]:
    token = request.cookies.get("sid")
    return _load_user(token) if token else None


def require_roles(*roles: str):
    """按角色放行：管理员全放行，其余角色按传入列表判断。"""

    def checker(user: dict = None):
        if user is None:
            raise HTTPException(status_code=401, detail="还没有登录，请先登录")
        if user["jiaoSe"] == "admin":
            return user
        if user["jiaoSe"] not in roles:
            raise HTTPException(status_code=403, detail="这个操作没有你的份")
        return user

    return checker
