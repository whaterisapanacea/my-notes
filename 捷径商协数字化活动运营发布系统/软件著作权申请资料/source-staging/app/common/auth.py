from fastapi import Request

from app.common.helpers import not_found
from app.dao import session_dao


def get_user_id(request: Request):
    token = request.cookies.get("token")
    if not token:
        not_found("还没有登录，先去登录页走一趟")
    user = session_dao.find_by_token(token)
    if not user:
        not_found("登录已过期，请重新登录")
    return user


def get_current_user(request: Request):
    row = get_user_id(request)
    return {
        "id": row["user_id"],
        "username": row["username"],
        "ming_cheng": row["ming_cheng"],
        "role": row["role"],
    }


def require_roles(*roles):
    # 页面里也拦一道，后端接口再拦一道，双保险
    def checker(request: Request):
        user = get_current_user(request)
        if user["role"] not in roles:
            not_found("当前角色没有这个操作的权限")
        return user

    return checker
