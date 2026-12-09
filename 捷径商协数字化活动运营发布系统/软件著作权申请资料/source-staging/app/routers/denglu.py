from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.common.auth import get_current_user
from app.models import DengLuIn
from app.services import user_service

router = APIRouter(prefix="/denglu")


@router.post("/login")
def deng_login(data: DengLuIn, request: Request):
    from app.common.login_guard import check as guard_check
    from app.common.login_guard import record_fail
    allowed, wait = guard_check(data.username)
    if not allowed:
        return JSONResponse(
            {"ok": False,
             "msg": "失败次数太多，账号临时锁定，%d 秒后再试" % wait},
            status_code=429)
    user = user_service.login(data.username, data.password)
    if not user:
        locked = record_fail(data.username)
        msg = "用户名或密码不对"
        if locked:
            msg = "失败次数太多，账号临时锁定15分钟"
        return JSONResponse({"ok": False, "msg": msg}, status_code=401)
    resp = JSONResponse({"ok": True, "user": {
        "id": user["id"], "username": user["username"],
        "ming_cheng": user["ming_cheng"], "role": user["role"]}})
    resp.set_cookie("token", user["token"], httponly=True,
                    max_age=7 * 24 * 3600, samesite="lax")
    return resp


@router.post("/logout")
def deng_logout(request: Request):
    from app.dao import session_dao
    token = request.cookies.get("token")
    if token:
        session_dao.delete_by_token(token)
    resp = JSONResponse({"ok": True, "msg": "已退出"})
    resp.delete_cookie("token")
    return resp


@router.get("/check")
def deng_check(request: Request):
    user = get_current_user(request)
    return {"ok": True, "user": user}


@router.post("/change-password")
async def change_password(request: Request):
    # 登录页改密码，改完把会话清掉重新登录
    user = get_current_user(request)
    import json
    body = await request.body()
    try:
        body = json.loads(body) if body else {}
    except ValueError:
        body = {}
    user_service.change_own_password(user["id"],
                                     body.get("old_password", ""),
                                     body.get("new_password", ""))
    resp = JSONResponse({"ok": True, "msg": "密码已修改，请重新登录"})
    resp.delete_cookie("token")
    return resp
