from fastapi import APIRouter, Request

from app.common.auth import require_roles
from app.models import YongHuIn, YongHuUpdateIn
from app.services import user_service

router = APIRouter(prefix="/yonghu")


@router.get("/list")
def list_yong_hu(request: Request, ming_cheng="", ye: int = 1, da_xiao: int = 10):
    require_roles("管理员")(request)
    return user_service.list_page(ming_cheng, ye, da_xiao)


@router.get("/menu")
def role_menu(request: Request):
    user = require_roles("管理员", "审核员", "普通会员")(request)
    return user_service.role_menu(user["role"])


@router.post("/add")
def add_yong_hu(request: Request, data: YongHuIn):
    require_roles("管理员")(request)
    user_id = user_service.add(data)
    return {"ok": True, "msg": "账号已创建", "id": user_id}


@router.post("/update")
def update_yong_hu(request: Request, data: YongHuUpdateIn):
    user = require_roles("管理员")(request)
    user_id = int(request.query_params.get("id", 0))
    user_service.update(user_id, data, user["id"])
    return {"ok": True, "msg": "账号已更新"}


@router.post("/reset-password")
async def reset_password(request: Request):
    user = require_roles("管理员")(request)
    import json
    body = await request.body()
    try:
        body = json.loads(body) if body else {}
    except ValueError:
        body = {}
    user_service.reset_password(int(request.query_params.get("id", 0)),
                                 body.get("password", ""))
    return {"ok": True, "msg": "密码已重置，该账号需要重新登录"}


@router.post("/delete")
def delete_yong_hu(request: Request):
    user = require_roles("管理员")(request)
    user_id = int(request.query_params.get("id", 0))
    user_service.delete(user_id, user["id"])
    return {"ok": True, "msg": "账号已删除"}
