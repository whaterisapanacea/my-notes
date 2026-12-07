"""登录相关路由：/login、/logout、/userinfo、/miMa/update。"""

from fastapi import APIRouter, Depends, HTTPException, Request, Response

from app.deps import get_current_user
from app.services import auth_service

router = APIRouter(tags=["auth"])


@router.post("/login")
def login(form: dict, response: Response):
    try:
        data = auth_service.login(form.get("account", ""),
                                  form.get("miMa", ""))
    except auth_service.AuthError as e:
        raise HTTPException(status_code=400, detail=e.msg)
    response.set_cookie("sid", data["token"], httponly=True,
                        max_age=7 * 24 * 3600, samesite="lax")
    return data


@router.post("/logout")
def logout(request: Request, response: Response,
           user: dict = Depends(get_current_user)):
    data = auth_service.logout(request.cookies.get("sid", ""), user)
    response.delete_cookie("sid")
    return data


@router.get("/userinfo")
def userinfo(user: dict = Depends(get_current_user)):
    return {"ok": True, "user": auth_service.userinfo(user)}


@router.post("/miMa/update")
def miMa_update(form: dict, user: dict = Depends(get_current_user)):
    try:
        auth_service.change_miMa(user, form.get("oldMiMa", ""),
                                 form.get("newMiMa", ""))
    except auth_service.AuthError as e:
        raise HTTPException(status_code=400, detail=e.msg)
    return {"ok": True}
