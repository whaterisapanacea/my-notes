from fastapi import APIRouter, Request

from app.common.auth import require_roles
from app.models import FenleiIn
from app.services import fenlei_service

router = APIRouter(prefix="/fenlei")


@router.get("/list")
def list_fenlei(request: Request, ming_cheng="", ye: int = 1, da_xiao: int = 10):
    require_roles("管理员", "审核员")(request)
    return fenlei_service.list_page(ming_cheng, ye, da_xiao)


@router.get("/public")
def public_fenlei(request: Request):
    return fenlei_service.public_names()


@router.get("/with-counts")
def with_counts(request: Request):
    require_roles("管理员", "审核员")(request)
    return fenlei_service.with_counts()


@router.post("/add")
def add_fenlei(request: Request, data: FenleiIn):
    require_roles("管理员")(request)
    fenlei_id = fenlei_service.add(data)
    return {"ok": True, "msg": "分类已添加", "id": fenlei_id}


@router.post("/update")
def update_fenlei(request: Request, data: FenleiIn):
    require_roles("管理员")(request)
    fenlei_id = int(request.query_params.get("id", 0))
    fenlei_service.update(fenlei_id, data)
    return {"ok": True, "msg": "分类已更新"}


@router.post("/delete")
def delete_fenlei(request: Request):
    require_roles("管理员")(request)
    fenlei_id = int(request.query_params.get("id", 0))
    fenlei_service.delete(fenlei_id)
    return {"ok": True, "msg": "分类已删除"}


@router.post("/reorder")
async def reorder_fenlei(request: Request):
    import json
    require_roles("管理员")(request)
    body = await request.body()
    try:
        items = json.loads(body) if body else []
    except ValueError:
        items = []
    fenlei_service.reorder(items)
    return {"ok": True, "msg": "排序已保存"}


@router.post("/move-order")
def move_order(request: Request):
    require_roles("管理员")(request)
    fenlei_id = int(request.query_params.get("id", 0))
    direction = int(request.query_params.get("dir", -1))
    from app.dao import fenlei_dao
    ok = fenlei_dao.move_order(fenlei_id, direction)
    if not ok:
        from app.common.helpers import bad_request
        bad_request("旁边没有分类可换了")
    return {"ok": True, "msg": "排序已调整"}
