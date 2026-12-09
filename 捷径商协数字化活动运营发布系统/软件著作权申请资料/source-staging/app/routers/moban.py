from fastapi import APIRouter, Request

from app.common.auth import require_roles
from app.models import MobanCloneIn, MobanIn
from app.services import moban_service

router = APIRouter(prefix="/moban")


@router.get("/list")
def list_moban(request: Request, ming_cheng="", ye: int = 1, da_xiao: int = 10):
    require_roles("管理员", "审核员")(request)
    return moban_service.list_page(ming_cheng, ye, da_xiao)


@router.get("/usage")
def usage_moban(request: Request, id: int = 0):
    require_roles("管理员", "审核员")(request)
    return moban_service.usage_list(id)


@router.get("/detail")
def detail_moban(request: Request, id: int = 0):
    require_roles("管理员", "审核员")(request)
    return moban_service.get(id)


@router.post("/add")
def add_moban(request: Request, data: MobanIn):
    require_roles("管理员")(request)
    moban_id = moban_service.add(data)
    return {"ok": True, "msg": "模板已保存", "id": moban_id}


@router.post("/update")
def update_moban(request: Request, data: MobanIn):
    require_roles("管理员")(request)
    moban_id = int(request.query_params.get("id", 0))
    moban_service.update(moban_id, data)
    return {"ok": True, "msg": "模板已更新"}


@router.post("/delete")
def delete_moban(request: Request):
    require_roles("管理员")(request)
    moban_id = int(request.query_params.get("id", 0))
    moban_service.delete(moban_id)
    return {"ok": True, "msg": "模板已删除"}


@router.post("/clone")
def clone_moban(request: Request, data: MobanCloneIn):
    require_roles("管理员")(request)
    src_id = int(request.query_params.get("id", 0))
    new_id = moban_service.clone(src_id, data.ming_cheng)
    return {"ok": True, "msg": "模板已复制", "id": new_id}
